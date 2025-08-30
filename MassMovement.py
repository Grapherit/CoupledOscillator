from manim import *
from typing import List, Tuple, Callable
import numpy as np

from manim.typing import Point3DLike

config.background_color = ManimColor('#351d47')
config.disable_caching = True
Text.set_default(font="TI-nspire")


def uncreate_scene(mobjects: Tuple[Mobject]) -> [Uncreate]:
    anims = []
    for mob in mobjects:
        try:
            anims.append(Uncreate(mob))
        except NotImplementedError:
            pass

    return anims


def build_scene(mass: List[float], x0: List[float], v0: List[float], k: List[float],
                body_size=0.4, border_color=BLUE_E, spring_color=GREY) -> VGroup:
    if not len(mass) == len(x0) == len(v0): raise ValueError("Mass, X0, and V0 require same length")
    if len(k) != (len(mass) + 1): raise ValueError("K must be one element longer than other lists")

    generate_equilibrium = lambda i: - 7 + (i + 1) * (14 / (len(mass) + 1))
    generate_x0 = lambda i: x0[i] - 7 + (i + 1) * (14 / (len(mass) + 1))
    generate_start_vector = lambda i: (generate_x0(i), 0, 0)

    bodies: VGroup = VGroup(
        [Mass(mass[i], generate_equilibrium(i), v0[i]).
             move_to((generate_start_vector(i))).
             scale(body_size).
             set_fill(WHITE, 1)
         for i in range(len(mass))]
    )

    for body in bodies: print(body)

    def make_updater(i) -> Callable[[Mass, float], None]:

        def generate_bodies(i: int) -> Tuple[Mass, Mass]:
            left_body = bodies[i - 1] if i > 0 else None
            right_body = bodies[i + 1] if i < len(bodies) - 1 else None
            return left_body, right_body

        def generate_relative_pos(i: int) -> Tuple[int, int]:
            left_body, right_body = generate_bodies(i)

            left_x = left_body.get_relative_x() if left_body is not None else 0
            right_x = right_body.get_relative_x() if right_body is not None else 0

            return left_x, right_x

        def oscillate_body(mob: Mass, dt: float):
            left_x, right_x = generate_relative_pos(i)

            left_f = -k[i] * (mob.get_relative_x() - left_x)
            right_f = -k[i + 1] * (mob.get_relative_x() - right_x)
            # print(f"Left F {i}: {left_f}")
            # print(f"Right F {i}: {right_f}")
            # print(f"Relative X {i}: {mob.get_relative_x()}")

            acceleration = (right_f + left_f) / mass[i]
            mob.v += acceleration * dt
            mob.shift([mob.v * dt, 0, 0])

        return oscillate_body

    def make_springs():
        def get_spring(start: Point3DLike,
                       end: Point3DLike,
                       num_zigs: int = 20, amplitude: float = 0.2):
            path = VMobject()
            direction = end - start
            length = np.linalg.norm(direction)
            unit = direction / length
            perp = np.array([-unit[1], unit[0], 0])  # perpendicular for zigzag

            points = [start]
            for i in range(1, num_zigs):
                alpha = i / num_zigs
                base = start + alpha * direction
                offset = amplitude * (-1) ** i * perp
                points.append(base + offset)
            points.append(end)

            return path.set_points_smoothly(points).set_color(spring_color)

        springs = VGroup()
        for i in range(len(bodies) + 1):
            if i == 0 or i == len(bodies):
                body = bodies[0] if i == 0 else bodies[-1]
                fixed_point = (LEFT * 7 if i == 0 else RIGHT * 7)
                body_edge = LEFT if i == 0 else RIGHT

                springs.add(always_redraw(lambda b=body, p=fixed_point, e=body_edge:
                                          get_spring(p + (b.get_center()[1] * UP), b.get_edge_center(e))))

            else:
                left_body = bodies[i - 1]
                right_body = bodies[i]
                springs.add(always_redraw(
                    lambda b1=left_body, b2=right_body:
                    get_spring(b1.get_edge_center(RIGHT), b2.get_edge_center(LEFT))
                ))

        return springs

    for i, mob in enumerate(bodies):
        mob.add_updater(make_updater(i))

    walls = VGroup(
        Rectangle(border_color, 2, 0.5, fill_opacity=1).move_to(LEFT * 7, aligned_edge=RIGHT),
        Rectangle(border_color, 2, 0.5, fill_opacity=1).move_to(RIGHT * 7, aligned_edge=LEFT),
        Rectangle(border_color, 0.6, 14, fill_opacity=1).move_to(DOWN * 0.4, aligned_edge=UP)
    )

    animation = VGroup(make_springs(), bodies, walls)
    return animation


def build_simple_harmonic_motion(mass: float, k: float, x0: float, v0: float,
                                 border_color: ManimColor = BLUE_E, spring_color: ManimColor = GREY
                                 ) -> VGroup:
    body = Mass(mass, x0, v0).move_to(x0 * RIGHT).scale(0.8).set_fill(WHITE, 1)

    def oscillate_body(mob: Mass, dt: float):
        extension = mob.get_x()
        force = -k * extension
        acceleration = force / mass

        mob.v += acceleration * dt
        mob.shift((mob.v * dt) * RIGHT)

    body.add_updater(oscillate_body)

    border = VGroup(
        Rectangle(border_color, 2, 0.7, fill_opacity=1).move_to(7 * LEFT, aligned_edge=RIGHT),
        Rectangle(border_color, 0.6, 15, fill_opacity=1).move_to(DOWN * 0.8, aligned_edge=UP)
    )

    def make_spring():
        def get_spring(start: Point3DLike,
                       end: Point3DLike,
                       num_zigs: int = 20, amplitude: float = 0.2):
            path = VMobject()
            direction = end - start
            length = np.linalg.norm(direction)
            unit = direction / length
            perp = np.array([-unit[1], unit[0], 0])

            points = [start]
            for i in range(1, num_zigs):
                alpha = i / num_zigs
                base = start + alpha * direction
                offset = amplitude * (-1) ** i * perp
                points.append(base + offset)
            points.append(end)

            return path.set_points_smoothly(points).set_color(spring_color)

        return always_redraw(lambda b=body: get_spring(LEFT * 7 + UP * b.get_y(), b.get_edge_center(LEFT)))

    return VGroup(border, body, make_spring())


class Mass(Square):
    def __init__(self,
                 mass: float,
                 x0: float,
                 v0: float) -> None:
        super().__init__()
        self.mass = mass
        self.x0 = x0
        self.v0 = v0

        self.v = v0

    def get_relative_x(self) -> float:
        return self.get_x() - self.x0

    def __str__(self):
        return f"""Mass: {self.mass}\nX0: {self.x0}\nv0: {self.v0}"""

class Introduction(Scene):
    def construct(self):
        mass: List[float] = [1, 1, 1, 1]
        x0: List[float] = [0, 0, 2, 0]
        v0: List[float] = [-3, -1, 0, 2]
        k: List[float] = [4 for i in range(5)]

        scene = build_scene(mass, x0, v0, k).shift(DOWN * 1.5)
        self.add(scene)
        self.wait(9.5)

        title = Text("Coupled Oscillators", font_size=120).shift(UP * 2)
        self.play(Write(title))
        self.wait(6.5)

        self.play(uncreate_scene(self.mobjects))

class SimpleHarmonicMotion(Scene):
    def construct(self):
        mass, k, x0, v0 = 1, 2, 4, 0
        scene = build_simple_harmonic_motion(mass, k, x0, v0).shift(DOWN * 3)
        body = scene[1]

        self.label = always_redraw(lambda: DecimalNumber(
            body.get_x(),
            num_decimal_places=2,
            font_size=52
        ).next_to(body, UP))

        title = Text("Simple Harmonic Motion", font_size=60).to_edge(UP)
        self.play(Write(title),
                  Add(scene, run_time=0.01),
                  Add(self.label, run_time=0.01))
        self.wait(6)


        formula = self.solve_differential()
        self.play(Unwrite(title), Uncreate(scene), run_time=0.3)

        self.verify_solution(formula)
        self.wait(4)

        self.play(*[FadeOut(mob) for mob in self.mobjects])
        self.wait(1)


    def solve_differential(self):
        hooke = MathTex("F", "=",  "-k", "{\\cdot}", "{\\Delta} l", font_size=60).\
            shift(UP)
        newton = MathTex("F", "=", "m", "{\\cdot}", "a", font_size=60). \
            next_to(hooke, DOWN, 0.5)
        self.play(Write(hooke))
        self.wait(10)
        self.play(Write(newton))
        self.wait(3)

        hooke_x = MathTex("F", "=",  "-k", "{\\cdot}", "x", font_size=60).\
            shift(UP)
        self.play(TransformMatchingTex(hooke, hooke_x))
        self.wait(2.5)

        combined = MathTex("m", "{\\cdot}", "a", "=", "-k", "{\\cdot}", "x", font_size=70).\
            shift(UP * 0.5)
        self.play(TransformMatchingTex(VGroup(newton, hooke_x), combined))
        self.wait(5)

        dot_notation = MathTex("m", "{\\cdot}", "\ddot x", "=", "-k", "{\\cdot}", "x", font_size=70).\
            shift(UP * 0.5)
        self.play(TransformMatchingTex(combined, dot_notation))
        self.wait(7)

        final_equation = MathTex("\ddot x", "+", "\\frac{k}{m}", "x", "=", "0", font_size=70).\
            shift(UP * 1.5)
        self.play(TransformMatchingTex(dot_notation, final_equation), Unwrite(self.label, run_time=0.01))
        self.wait(17.5)

        arrow = Arrow(start=UP*0.8, end=DOWN*0.5)
        solution = MathTex("x(t)", "=", "A", "\\cos(", "\\sqrt{\\frac{k}{m}}", "t", "+", "\\phi", ")", font_size=70).\
            shift(DOWN)
        self.play(GrowArrow(arrow), Write(solution))
        self.wait(11)

        self.remove(final_equation, arrow)
        self.play(solution.animate.shift(UP * 2.5))

        return solution

    def verify_solution(self, formula):
        velocity = MathTex("\\dot{x}(t) = -A\\sqrt{\\frac{k}{m}} \\sin(\\sqrt{\\frac{k}{m}} t + \\phi)", font_size=60).next_to(formula,
                                                                                                               DOWN)
        acceleration = MathTex("\\ddot{x}(t)=-A\\frac{k}{m}\\cos(\\sqrt{\\frac{k}{m}} t + \\phi)", font_size=60).next_to(
            velocity, DOWN)
        self.play(LaggedStart(
            Write(velocity),
            Write(acceleration),
            lag_ratio=0.3,
            run_time=0.8
        ))
        self.wait(0.5)

        self.play(LaggedStart(
            Unwrite(velocity),
            acceleration.animate.shift(UP),
            lag_ratio=0.5,
        ))

        derivatives = VGroup(formula, acceleration)
        self.play(derivatives.animate.scale(0.7).arrange(DOWN).to_edge(UP), run_time=0.5)

        equation = MathTex("\ddot x", "+", "\\frac{k}{m}", "x", "=", "0", font_size=70).shift(DOWN)
        self.play(Write(equation))
        substitution = (MathTex("-A\\frac{k}{m}\\cos(\\sqrt{\\frac{k}{m}} t + \\phi)",
                               "+", "A", "\\frac{k}{m}",
                               "\\cos(", "\\sqrt{\\frac{k}{m}}", "t", "+", "\\phi", ")", "=", "0")
                        .move_to(equation))
        self.play(TransformMatchingTex(equation, substitution))
        without_cosine = (MathTex("-A", "\\frac{k}{m}", "+", "A", "\\frac{k}{m}", "=", "0")
                          .move_to(substitution))
        self.play(TransformMatchingTex(substitution, without_cosine))

        A_A = (MathTex("A", "-A", "=", "0")
               .move_to(without_cosine))
        self.play(TransformMatchingTex(without_cosine, A_A))

        true = MathTex("0", "=", "0").move_to(A_A)
        self.play(ReplacementTransform(A_A, true))

class CoupledOscillatorDevelopment(Scene):
    def construct(self):
        masses = [1, 0.5]
        x0 = [0, 0]
        v0 = [0, 0]
        k = [2 for _ in range(3)]

        self.masses = masses
        self.scene = build_scene(masses, x0, v0, k).shift(DOWN * 2)
        self.bodies = self.scene[1]
        self.add(self.scene)

        self.wait(11)
        self.introduce_position_labels()
        self.start_motion()
        self.pause_and_show_displacements()
        self.reset_to_equilibrium()
        self.label_constants()
        self.wait(1)
        self.show_net_force_equations()
        self.combine_equations()
        self.Q_substitution()
        self.q_to_x()
        self.wait(1)
        self.play(Uncreate(self.scene), run_time=0.5)

    def introduce_position_labels(self):
        self.wait(1)
        bodies = self.bodies

        labels = VGroup(*(
            Tex(f"$x_{i}$").next_to(mass, DOWN, buff=1.2)
            for mass, i in zip(bodies, range(1, 3))
        ))
        arrows = VGroup(*(
            Arrow(start=label.get_top(), end=body.get_bottom(), buff=0.15)
            for label, body in zip(labels, bodies)
        ))
        self.play(Create(labels), Create(arrows))

        equilibrii = VGroup(*(
            Tex(f"$x_{i}=0$").next_to(mass, DOWN, buff=1.2)
            for mass, i in zip(bodies, range(1, 3))
        ))
        self.play(Transform(labels, equilibrii))
        self.wait(6)
        self.play(Uncreate(labels), Uncreate(arrows))

    def start_motion(self):
        self.bodies[0].v = -6
        self.bodies[1].v = 5
        self.wait(3)

    def pause_and_show_displacements(self):
        bodies = self.bodies
        scene = self.scene
        masses = self.masses

        bodies.suspend_updating()
        self.wait(2.5)

        self.generate_equilibrium = lambda i: (-7 + (i + 1) * (14 / (len(masses) + 1)), -2, 0)

        distance_arrows = VGroup(*[
            DoubleArrow(self.generate_equilibrium(i), (body.get_x(LEFT), -2, 0))
            for body, i in zip(bodies, range(2))
        ])
        distances = VGroup(*[
            Tex(f"$x_{i}$").next_to(arrow, UP, buff=0.3)
            for arrow, i in zip(distance_arrows, range(1, 3))
        ])
        colours = [GREEN, BLUE]
        equilibrii_dots = VGroup(*[
            Dot(self.generate_equilibrium(i), color=colours[i])
            for i in range(2)
        ])

        self.play(*(
            square.animate.set_color(colours[i])
            for square, i in zip(bodies, range(2))
        ), Create(equilibrii_dots))

        self.play(Create(distance_arrows, lag_ratio=0), Create(distances, lag_ratio=0),
                  Indicate(scene[0][0]), Indicate(scene[0][2]))
        self.wait(2.5)

        self.play(Uncreate(distance_arrows), Uncreate(distances),
                  Uncreate(equilibrii_dots), bodies.animate.set_color(WHITE))

        bodies.suspend_updating()

        middle_arrow = DoubleArrow(
            self.bodies[0].get_center(),
            self.bodies[1].get_center(),
            buff=0.5
        )
        label = Tex("$x_2 - x_1$").next_to(middle_arrow, UP, buff=0.3)

        self.play(GrowArrow(middle_arrow), Write(label))
        self.wait(9)
        self.play(Uncreate(middle_arrow), Unwrite(label))

    def reset_to_equilibrium(self):
        self.play(*[
            self.bodies[i].animate.move_to(self.generate_equilibrium(i))
            for i in range(2)
        ])
        self.wait(1)

    def label_constants(self):
        spring_constants = VGroup(*[
            Tex("k").next_to(spring, UP)
            for spring in self.scene[0]
        ])
        self.play(Create(spring_constants))

        mass_constants = VGroup(*[
            Tex("m").next_to(body, UP)
            for body in self.bodies
        ])
        self.play(Uncreate(spring_constants), Create(mass_constants), lag_ratio=1)

        self.wait(2.5)
        self.play(Uncreate(mass_constants, lag_ratio=0))

    def show_net_force_equations(self):
        net_force_eqns = VGroup(*(
            MathTex(f"\\sum F_{i}", "=", "-k", f"x_{i}", "-", "k", f"(x_{i} - x_{3-i})")
            for i in range(1, 3)
        )).arrange(RIGHT, buff=2).shift(UP * 2.5)

        self.play(Create(net_force_eqns))

        updated_eqns = VGroup(*(
            MathTex(f"\\sum F_{i} =", "-2", "k", f"x_{i}", "+", "k", f"x_{3-i}")
            .move_to(net_force_eqns[i - 1])
            for i in range(1, 3)
        ))

        self.play(ReplacementTransform(net_force_eqns, updated_eqns))
        self.wait(4)

        second_law = VGroup(*[
            MathTex("m", "a", "=", "-2", "k", f"x_{i}", "+", "k", f"x_{3 - i}")
            .move_to(net_force_eqns[i - 1])
            for i in range(1, 3)
        ])

        a_to_double_dot = VGroup(*[
            MathTex("m",  f"\\ddot x_{i}", "=", "-2", "k", f"x_{i}", "+", "k", f"x_{3 - i}")
            .move_to(net_force_eqns[i - 1])
            for i in range(1, 3)
        ])

        self.play(ReplacementTransform(updated_eqns, second_law))
        self.wait()
        self.play(TransformMatchingTex(second_law, a_to_double_dot), run_time=0.5)
        self.wait(2)

        divided_m = VGroup(*[
            MathTex(f"\\ddot x_{i} =", "-2", "\\frac{k}{m}", f"x_{i}", "+", "\\frac{k}{m}", f"x_{3 - i}")
            .move_to(net_force_eqns[i - 1])
            for i in range(1, 3)
        ])
        common_factor = VGroup(*[
            MathTex(f"\\ddot x_{i} =", "-\\frac{k}{m}", "(2", f"x_{i}", "-", f"x_{3 - i})")
            .move_to(net_force_eqns[i - 1])
            for i in range(1, 3)
        ])
        equals_zero = VGroup(*[
            MathTex(f"\\ddot x_{i}", "+", "\\frac{k}{m}", "(2", f"x_{i}", "-", f"x_{3 - i})", "=", "0")
            .move_to(net_force_eqns[i - 1])
            for i in range(1, 3)
        ])

        self.play(ReplacementTransform(a_to_double_dot, divided_m), run_time=0.5)
        self.play(ReplacementTransform(divided_m, common_factor), run_time=0.5)
        self.play(ReplacementTransform(common_factor, equals_zero), run_time=0.5)
        self.wait(1.5)

        self.play(equals_zero.animate.arrange(DOWN).shift(UP*2 + RIGHT * 0.5))
        brace = Brace(equals_zero, LEFT)
        self.play(GrowFromCenter(brace))

        self.reference_equations = VGroup(equals_zero, brace)
        self.play(self.reference_equations.animate.scale(0.8).to_edge(RIGHT + UP))

    def combine_equations(self):
        plus = Tex("+").next_to(self.reference_equations, LEFT)
        self.play(Create(plus), run_time=0.5)

        added = MathTex("\\ddot x_1", "+", "\\ddot x_2", "+",
                        "\\frac{k}{m}", "(2", f"x_1", "-", f"x_2)", "+",
                        "\\frac{k}{m}", "(", "2", "x_2", "-", "x_1", ")", "=", "0")
        self.play(Create(added), Indicate(plus))

        combined_added = MathTex("\\ddot x_1", "+", "\\ddot x_2", "+",
                                   "\\frac{k}{m}", "(2", "x_1", "-", f"x_2", "+", "2", "x_2", "-", "x_1", ")", "= 0")
        self.play(TransformMatchingTex(added, combined_added), run_time=0.5)

        simplified_added = MathTex("\\ddot x_1", "+", "\\ddot x_2", "+",
                                   "\\frac{k}{m}", "(", "x_1", "+", "x_2", ")", "= 0")
        self.play(TransformMatchingTex(combined_added, simplified_added), run_time=0.5)

        self.play(simplified_added.animate.to_edge(UP + LEFT), Uncreate(plus), run_time=0.5)

        minus = Tex("-").scale(2).next_to(self.reference_equations, LEFT)
        self.play(Create(minus), run_time=0.5)

        subtracted = MathTex("\\ddot x_1", "-", "\\ddot x_2", "+",
                        "\\frac{k}{m}", "(2", f"x_1", "-", f"x_2)", "-",
                        "\\frac{k}{m}", "(", "2", "x_2", "-", "x_1", ")", "=", "0")
        self.play(Create(subtracted), Indicate(minus))

        combined_subtracted = MathTex("\\ddot x_1", "+", "\\ddot x_2", "-",
                                   "\\frac{k}{m}", "(2", "x_1", "-", f"x_2", "-", "2", "x_2", "+", "x_1", ")", "= 0")
        self.play(TransformMatchingTex(subtracted, combined_subtracted), run_time=0.75)

        nearly_simplified_subtracted = MathTex("\\ddot x_1", "-", "\\ddot x_2", "+",
                                        "\\frac{k}{m}", "(", "3", "x_1", "-", "3", "x_2", ")", "= 0")
        self.play(TransformMatchingTex(combined_subtracted, nearly_simplified_subtracted), run_time=0.75)

        simplified_subtracted = MathTex("\\ddot x_1", "-", "\\ddot x_2", "+",
                                        "\\frac{3k}{m}", "(", "x_1", "-", "x_2", ")", "= 0")
        self.play(TransformMatchingTex(nearly_simplified_subtracted, simplified_subtracted), run_time=0.75)

        self.play(simplified_subtracted.animate.next_to(simplified_added, DOWN))

        # self.wait(1)

        self.simplified = VGroup(simplified_added, simplified_subtracted)

        self.play(Uncreate(self.reference_equations, run_time=0.5), Uncreate(minus, run_time=0.5),
                  self.simplified.animate.arrange(DOWN).move_to(ORIGIN + UP))
        self.wait(2)
        self.play(self.simplified.animate.to_edge(LEFT + UP))

    def Q_substitution(self):
        q1 = MathTex("Q_1 = x_1 + x_2")
        q1_dot = MathTex("\\ddot Q_1 = \\ddot x_1 + \\ddot x_2")
        q1_together = VGroup(q1, q1_dot).arrange(DOWN)

        q2 = MathTex("Q_2 = x_1 - x_2")
        q2_dot = MathTex("\\ddot Q_2 = \\ddot x_1 - \\ddot x_2")
        q2_together = VGroup(q2, q2_dot).arrange(DOWN)

        q_together = VGroup(q1_together, q2_together).arrange(RIGHT, buff=1.5)
        self.play(Create(q_together))
        self.wait(5)
        self.play(q_together.animate.scale(0.7).to_edge(UP),
                  self.simplified.animate.move_to((0, 0, 0)))
        self.wait(7)

        add, subtract = self.simplified
        add_q = MathTex("\\ddot Q_1", "+","\\frac{k}{m}", "Q_1", "= 0")
        subtract_q = MathTex("\\ddot Q_2", "+","\\frac{3k}{m}", "Q_2", "= 0")
        q_updated = VGroup(add_q, subtract_q).arrange(DOWN)

        # self.play(Indicate(add))
        # self.play(Indicate(subtract))

        self.play(TransformMatchingTex(add, add_q))
        self.wait(3)
        self.play(TransformMatchingTex(subtract, subtract_q))

        self.play(Uncreate(q_together))
        self.play(q_updated.animate.shift(UP + LEFT*3))
        self.wait(6)

        q_solution = VGroup(
            MathTex("Q_1 (t) = A_1 \\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1)"),
            MathTex("Q_2 (t) = A_2 \\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)")
        ).arrange(DOWN)

        arrows = VGroup(*[
            Arrow(equation.get_edge_center(RIGHT), equation.get_edge_center(RIGHT) + 2*RIGHT)
            for equation in q_updated
        ])

        q_solution.next_to(arrows, RIGHT)
        self.play(LaggedStart(Write(arrows), Write(q_solution), lag_ratio=0.5, run_time=2))
        self.wait(2)

        self.play(Uncreate(q_solution), Uncreate(q_updated), Uncreate(arrows), run_time=0.5)

    def q_to_x(self):
        x_together = VGroup(
            MathTex("x_1 = \\frac{Q_1 + Q_2}{2}"),
            MathTex("x_2 = \\frac{Q_1 - Q_2}{2}")
        ).arrange(DOWN, buff=1).shift(UP)

        self.play(Write(x_together))
        self.wait(2)

        x_expanded = VGroup(
            MathTex("x_1(t) = \\frac{A_1 \\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1) "
                    "+ A_2 \\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2}{2})"),
            MathTex("x_2(t) = \\frac{A_1 \\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1)"
                    " - A_2 \\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2}{2})")
        ).arrange(DOWN, buff=1).shift(UP)
        self.play(ReplacementTransform(x_together, x_expanded))

        x_final = VGroup(
            MathTex("x_1(t) = \\frac{1}{2}A_1 \\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1) "
                    "+ \\frac{1}{2}A_2 \\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)"),
            MathTex("x_2(t) = \\frac{1}{2}A_1 \\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1)"
                    " - \\frac{1}{2}A_2 \\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)")
        ).arrange(DOWN, buff=1).shift(UP)
        self.play(ReplacementTransform(x_expanded, x_final), run_time=0.5)

class NotPeriodic(Scene):
    def construct(self):
        self.sines()
        self.irrational_ratio()

        self.wait(7.5)
        self.play(uncreate_scene(self.mobjects), run_time=0.5)
        self.wait(0.25)

    def sines(self):
        x_final = VGroup(
            MathTex("x_1(t) = \\frac{1}{2}A_1", "\\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1) ",
                    "+ \\frac{1}{2}A_2", "\\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)"),
            MathTex("x_2(t) = \\frac{1}{2}A_1", "\\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1) ",
                    "- \\frac{1}{2}A_2", "\\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)")
        ).arrange(DOWN, buff=1).shift(UP)
        self.add(x_final)
        self.wait(3)

        x_single = MathTex("x(t) = \\frac{1}{2}A_1", "\\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1) ",
                    "+ \\frac{1}{2}A_2", "\\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)").move_to(x_final)
        self.play(ReplacementTransform(x_final, x_single))
        self.wait(3)

        self.play(*(Indicate(sine) for sine in [x_single[1], x_single[3]]) )
        self.wait(3)
        self.play(Uncreate(x_single))

        sine = MathTex("\\sin(2x)", "+", "\\sin(3x)").to_edge(UP)
        colors = [GREEN, WHITE, BLUE]
        for sin, color in zip(sine, colors): sin.set_color(color)

        axes = Axes(
            x_range=[0, 2*PI],
            y_range=[-3,3],
            tips=False
        )
        self.play(Create(axes), Write(sine))

        sin_2 = axes.plot(lambda x: np.sin(2*x), color=GREEN)
        self.play(Create(sin_2), Indicate(sine[0]), run_time=2)
        # period = DoubleArrow([-5, 1.3, 0], [-5, 1.3, 0] + RIGHT * 10 / (6*PI))

        sin_3 = axes.plot(lambda x: np.sin(3*x), color=BLUE)
        self.play(Create(sin_3), Indicate(sine[2]), run_time=2)

        # sin_2_period = DoubleArrow([-5, 1.3, 0], [-5, 1.3, 0] + RIGHT * 10 / (6*PI)).set_color(GREEN)
        sin_2_period = (DoubleArrow(axes.c2p(0, 1.5), axes.c2p(PI, 1.5))
                        .set_color(GREEN))
        sin_3_period = (DoubleArrow(axes.c2p(0, 2.3), axes.c2p(2*PI/3, 2.3))
                        .set_color(BLUE))
        self.play(
            LaggedStart(GrowArrow(sin_2_period), GrowArrow(sin_3_period),
                        lag_ratio=0.5,
                        run_time=2)
        )

        periods = VGroup(*(
            MathTex("\\pi").next_to(sin_2_period, RIGHT),
            MathTex("\\frac{2\\pi}{3}").next_to(sin_3_period, RIGHT)
        ))
        self.play(Create(periods))

        self.wait(2)

        lcm = MathTex("lcm(", "\\pi ", "," "\\frac{2\\pi}{3}", ") = 2\\pi",
                      tex_to_color_map={"\\pi ": GREEN, "\\frac{2\\pi}{3}": BLUE}).to_edge(DOWN)
        self.play(Write(lcm))

        sin_together = axes.plot(lambda x: np.sin(2*x) + np.sin(3*x))
        long_period = DoubleArrow(axes.c2p(0, -2), axes.c2p(2*PI, -2))
        pi_period = MathTex("2\\pi").next_to(long_period, RIGHT)
        self.play(Create(sin_together), Indicate(sine), run_time=2)
        self.play(GrowArrow(long_period), Write(pi_period))

        self.wait(1)

        dots = VGroup(*(Dot((-5, 0, 0)) for i in range(3)))
        self.play(*(
            MoveAlongPath(dot, sin, run_time=5)
            for dot, sin in zip(dots, [sin_2, sin_3, sin_together])
        ), run_time=6)

        self.play(*uncreate_scene(self.mobjects))

        self.wait(2)


    def irrational_ratio(self):
        x_final = MathTex("x(t) = \\frac{1}{2}A_1", "\\cos( \\sqrt{\\frac{k}{m}} t + \\phi_1) ",
                    "+ \\frac{1}{2}A_2", "\\cos( \\sqrt{\\frac{3k}{m}} t + \\phi_2)",
                          tex_to_color_map={"\\sqrt{\\frac{k}{m}}":BLUE, "\\sqrt{\\frac{3k}{m}}":GREEN}).shift(UP)
        self.play(Write(x_final), run_time=0.5)
        self.wait(1.5)
        cosine = MathTex("x(t) = ", "\\cos(", "\\sqrt{\\frac{k}{m}}", " t) ",
                    "+", "\\cos(", "\\sqrt{\\frac{3k}{m}}", " t)",
                    tex_to_color_map={"\\sqrt{\\frac{k}{m}}":BLUE, "\\sqrt{\\frac{3k}{m}}":GREEN}).shift(UP)
        self.play(TransformMatchingTex(x_final, cosine))
        self.wait(3)

        periods = VGroup(
            MathTex("\\text{Period}=").next_to(cosine, DOWN).shift(LEFT*3 + DOWN*1),
            MathTex("\\frac{2\\pi}{\\sqrt{\\frac{k}{m}}}", color=BLUE).next_to(cosine[2], DOWN).shift(DOWN*0.5),
            MathTex("\\frac{2\\pi}{\\sqrt{\\frac{3k}{m}}}", color=GREEN).next_to(cosine[6], DOWN).shift(DOWN*0.5)
        )
        self.play(Write(periods))

        cos_and_periods = VGroup(cosine, periods)
        self.play(cos_and_periods.animate.shift(UP))

        self.play(Uncreate(periods[0]))
        periods.remove(periods[0])


        ratio = VGroup(
            periods[0],
            Text(":").move_to(periods),
            periods[-1]
        )

        self.play(Create(ratio[1]), ratio.animate.move_to(ORIGIN).arrange(RIGHT), run_time=0.5)

        ratio += MathTex("=", "\\sqrt{3}").next_to(periods, RIGHT)
        self.play(Create(ratio[-1]), ratio.animate.arrange(RIGHT).move_to(ORIGIN), run_time=0.5)

        self.play(Indicate(ratio[3][1]))

class Conclusion(Scene):
    def construct(self):
        masses = [1, 1, 1]
        x0 = [-1, 0, -1]
        v0 = [-3, 1, 0]
        k = [2] * 4

        simple = build_simple_harmonic_motion(1, 5, 2, 0).shift(UP * 2)
        complex = build_scene(masses, x0, v0, k, 0.4).shift(DOWN * 2)

        self.add(*simple)
        self.wait(8)

        self.add(*complex)
        self.wait(22)

        self.remove(*self.mobjects)
        self.wait(0.5)
        self.play(Write(Text("Thank you for watching!", font_size=70)))
        self.wait(1)
