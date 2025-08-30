from manim import *
config.background_color = ManimColor('#351d47')

class TwoBody(Scene):
    def construct(self):
        masses = [1, 1]
        starting_velocities = [0, 2]
        starting_position = [0, 0]

        def generate_starting_position(i, starting_positions=starting_position, length=len(masses)):
            return starting_positions[i] - 7 + (i + 1) * (14 / (length + 1))

        bodies = VGroup()
        velocities = Group()
        forces = Group()
        positions = Group()

        for i in range(len(masses)):
            bodies += Square().move_to((generate_starting_position(i), 0, 0)).scale(0.4).set_fill(WHITE, 1)
            velocities.add(ValueTracker(starting_velocities[i]))
            forces.add(ValueTracker(0))
            positions.add(ValueTracker(0))

        def make_updater(left_body: Mobject, right_body: Mobject,
                         left_k: float, right_k: float, mass: float, i: int,
                         current_velocity: ValueTracker, force: ValueTracker = ValueTracker(), position: ValueTracker = ValueTracker()):
            def oscillate_body(mob: Mobject, dt: float) -> None:
                x = mob.get_x() - generate_starting_position(i)
                left_x = left_body.get_x() - generate_starting_position(i-1) if left_body is not None else 0
                right_x = right_body.get_x() - generate_starting_position(i+1) if right_body is not None else 0

                left_f = -left_k * (x - left_x)
                right_f = -right_k * (x - right_x)
                acceleration = (right_f + left_f) / mass

                force.set_value(right_f + left_f)
                new_velocity = current_velocity.get_value() + acceleration * dt
                current_velocity.set_value(new_velocity)
                mob.shift([new_velocity * dt, 0, 0])
                position.set_value(mob.get_x() - generate_starting_position(i))
            return oscillate_body

        for i, body in enumerate(bodies):
            left_body = bodies[i - 1] if i - 1 >= 0 else None
            right_body = bodies[i + 1] if i < len(bodies) - 1 else None

            body.add_updater(make_updater(left_body, right_body, 1, 1, masses[i], i, velocities[i], forces[i], positions[i]))

        # def make_tracker_labels(trackers, edge_direction=UP + RIGHT, scale=0.5, decimals=2, buff=0.3):
        #     labels = VGroup()
        #     for tracker in trackers:
        #         label = DecimalNumber(tracker.get_value(), num_decimal_places=decimals).scale(scale)
        #         label.add_updater(lambda m, t=tracker: m.set_value(t.get_value()))
        #         labels.add(label)
        #
        #     labels.arrange(DOWN, buff=buff).to_edge(edge_direction)
        #     return labels
        #
        # self.add(make_tracker_labels(positions, UP+LEFT))
        # self.add(make_tracker_labels(forces, UP+RIGHT))

        def get_spring(start, end, num_zigs=20, amplitude=0.2):
            path = VMobject()
            direction = end - start
            length = np.linalg.norm(direction)
            unit = direction / length
            perp = np.array([-unit[1], unit[0], 0])  # perpendicular for zigzag

            points = [start]
            for i in range(1, num_zigs):
                alpha = i / num_zigs
                base = start + alpha * direction
                offset = amplitude * (-1)**i * perp
                points.append(base + offset)
            points.append(end)

            return path.set_points_smoothly(points)


        springs = VGroup()
        for i in range(len(bodies) + 1):
            if i == 0:
                springs.add(always_redraw(lambda b=bodies[0]: get_spring(LEFT * 7, b.get_edge_center(LEFT))))
            elif i == len(bodies):
                springs.add(always_redraw(lambda b=bodies[-1]: get_spring(b.get_edge_center(RIGHT), RIGHT * 7)))
            else:
                springs.add(always_redraw(lambda b1=bodies[i - 1], b2=bodies[i]:
                                            get_spring(b1.get_edge_center(RIGHT), b2.get_edge_center(LEFT))))

        self.add(springs)
        self.add(bodies)
        self.wait(10)


class MultiBody(Scene):
    def construct(self):
        masses = [1, 1, 1]
        starting_velocities = [0, 2, 0]
        starting_position = [0, 1, 0]

        def generate_starting_position(i, starting_positions=starting_position, length=len(masses)):
            return starting_positions[i] - 7 + (i + 1) * (14 / (length + 1))

        bodies = VGroup()
        velocities = Group()
        forces = Group()
        positions = Group()

        for i in range(len(masses)):
            bodies += Square().move_to((generate_starting_position(i), 0, 0)).scale(0.4).set_fill(WHITE, 1)
            velocities.add(ValueTracker(starting_velocities[i]))
            forces.add(ValueTracker(0))
            positions.add(ValueTracker(0))

        def make_updater(left_body: Mobject, right_body: Mobject,
                         left_k: float, right_k: float, mass: float, i: int,
                         current_velocity: ValueTracker, force: ValueTracker = ValueTracker(), position: ValueTracker = ValueTracker()):
            def oscillate_body(mob: Mobject, dt: float) -> None:
                x = mob.get_x() - generate_starting_position(i)
                left_x = left_body.get_x() - generate_starting_position(i-1) if left_body is not None else 0
                right_x = right_body.get_x() - generate_starting_position(i+1) if right_body is not None else 0

                left_f = -left_k * (x - left_x)
                right_f = -right_k * (x - right_x)
                acceleration = (right_f + left_f) / mass

                force.set_value(right_f + left_f)
                new_velocity = current_velocity.get_value() + acceleration * dt
                current_velocity.set_value(new_velocity)
                mob.shift([new_velocity * dt, 0, 0])
                position.set_value(mob.get_x() - generate_starting_position(i))
            return oscillate_body

        for i, body in enumerate(bodies):
            left_body = bodies[i - 1] if i - 1 >= 0 else None
            right_body = bodies[i + 1] if i < len(bodies) - 1 else None

            body.add_updater(make_updater(left_body, right_body, 1, 1, masses[i], i, velocities[i], forces[i], positions[i]))

        def get_spring(start, end, num_zigs=(20 - 3*(len(bodies) - 1)), amplitude=0.2):
            path = VMobject()
            direction = end - start
            length = np.linalg.norm(direction)
            unit = direction / length
            perp = np.array([-unit[1], unit[0], 0])  # perpendicular for zigzag

            points = [start]
            for i in range(1, num_zigs):
                alpha = i / num_zigs
                base = start + alpha * direction
                offset = amplitude * (-1)**i * perp
                points.append(base + offset)
            points.append(end)

            return path.set_points_smoothly(points)


        springs = VGroup()
        for i in range(len(bodies) + 1):
            if i == 0:
                springs.add(always_redraw(lambda b=bodies[0]: get_spring([-7, b.get_edge_center(LEFT)[1], 0], b.get_edge_center(LEFT))))
            elif i == len(bodies):
                springs.add(always_redraw(lambda b=bodies[-1]: get_spring(b.get_edge_center(RIGHT), [7, b.get_edge_center(LEFT)[1], 0])))
            else:
                springs.add(always_redraw(lambda b1=bodies[i - 1], b2=bodies[i]:
                                            get_spring(b1.get_edge_center(RIGHT), b2.get_edge_center(LEFT))))

        self.add(springs)
        self.add(bodies.to_edge(DOWN, 2))
        self.wait(20)


class SpringDemo(Scene):
    def construct(self):
        # Create two moving dots
        left = Dot(LEFT * 3)
        right = Dot(RIGHT * 3)
        self.add(left, right)

        # Function to draw a zigzag spring between two points
        def get_spring(start, end, num_zigs=20, amplitude=0.2):
            path = VMobject()
            direction = end - start
            length = np.linalg.norm(direction)
            unit = direction / length
            perp = np.array([-unit[1], unit[0], 0])  # perpendicular for zigzag

            points = [start]
            for i in range(1, num_zigs):
                alpha = i / num_zigs
                base = start + alpha * direction
                offset = amplitude * (-1)**i * perp
                points.append(base + offset)
            points.append(end)

            return path.set_points_smoothly(points)

        # Redraw spring as dots move
        spring = always_redraw(lambda: get_spring(left.get_center(), right.get_center()))

        self.add(spring)

        # Animate one dot to stretch the spring
        self.play(right.animate.shift(RIGHT * 2), run_time=2)
        self.play(right.animate.shift(LEFT * 2), run_time=2)
        self.wait()
