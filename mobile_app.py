from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.window import Window


class MobileHomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=24, spacing=16)
        title = Label(text="⚔️ FRUIT X ARENA ⚔️", font_size=42, size_hint=(1, 0.3))
        description = Label(text="Mobile hand blade arena. Use your device camera and touch input.", font_size=18, size_hint=(1, 0.2))
        launch_button = Button(text="Launch Game", size_hint=(1, 0.18))
        launch_button.bind(on_press=self.open_game)
        layout.add_widget(title)
        layout.add_widget(description)
        layout.add_widget(launch_button)
        self.add_widget(layout)

    def open_game(self, instance):
        from fruit_x_arena import main
        main()


class FruitXArenaMobileApp(App):
    def build(self):
        Window.clearcolor = (0.03, 0.05, 0.12, 1)
        sm = ScreenManager()
        sm.add_widget(MobileHomeScreen(name="home"))
        return sm


if __name__ == "__main__":
    FruitXArenaMobileApp().run()
