from manim import *
from copy import deepcopy

class ShowMultiplication(Scene):
    def construct(self):
        args_list = [
            (2, True),
            (0.5, True),
            (-3, True),
            (-3, True),
            (2, True),
            (6, True),
        ]

        for i, (num, show_original_line) in enumerate(args_list):
            self.clear()
            self.show_multiplication_scene(num, show_original_line)
            self.wait(1)

    def show_multiplication_scene(self, num, show_original_line):
        # Create base number line
        x_range = [-10, 10, 1]
        number_line = NumberLine(x_range=x_range, include_numbers=True)
        number_line.set_color(WHITE)
        self.play(Create(number_line))
        self.wait(0.5)

        if show_original_line:
            # Create and shift the original line copy
            copied_line = deepcopy(number_line)
            copied_line.set_color(GREEN).shift(DOWN)
            self.play(Create(copied_line))
            self.wait(0.5)

        # Visualize multiplication with an arrow
        if num != 0:
            arrow = Arrow(start=number_line.n2p(0), end=number_line.n2p(num), buff=0)
            arrow.set_color(YELLOW)
            label = MathTex(f"\\times {num}").next_to(arrow, UP)
            self.play(GrowArrow(arrow), Write(label))
            self.wait(1)
        else:
            dot = Dot(number_line.n2p(0))
            label = MathTex("0").next_to(dot, UP)
            self.play(FadeIn(dot), Write(label))
            self.wait(1)
