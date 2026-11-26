from manim import *
import numpy as np


class ConicalTankRateOfChange(Scene):

  def construct(self):
    # Title
    title = Text("Rates of Change: Conical Tank", font_size=36).to_corner(
        UP + LEFT
    )
    self.play(Write(title))

    # Parameters for the cone
    height = 4
    radius = 2
    # Tank geometry (upside down cone)
    tank = Polygon(
        np.array([-radius, height, 0]),
        np.array([radius, height, 0]),
        np.array([0, 0, 0]),
        color=WHITE,
        stroke_width=3,
    )
    tank.set_fill(BLUE_E, opacity=0.2)
    tank_group = VGroup(tank).center()

    self.play(Create(tank_group))

    # Water level initialization (ValueTracker for dynamic height)
    water_height = ValueTracker(0.5)

    # Dynamic water level using always_redraw
    def get_water():
      h = water_height.get_value()
      # Radius at current height by similar triangles: r/h = R/H => r = (R/H)*h
      curr_r = (radius / height) * h
      # Water polygon inside the cone
      water = Polygon(
          np.array([-curr_r, h, 0]),
          np.array([curr_r, h, 0]),
          np.array([0, 0, 0]),
          color=BLUE,
          stroke_width=0,
      )
      water.set_fill(BLUE, opacity=0.6)
      return water

    water_surface = always_redraw(get_water)
    self.add(water_surface)

    # Labels for radius and height
    radius_label = MathTex("r").add_updater(lambda m: m.next_to(water_surface))
    height_label = MathTex("h").add_updater(lambda m: m.next_to(water_surface, RIGHT))

    self.play(FadeIn(water_surface))

    # Animate water level rising
    self.play(water_height.animate.set_value(3.5), run_time=4, rate_func=linear)
    self.wait(2)