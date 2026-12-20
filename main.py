import ast
import operator
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput

SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_eval(expr: str) -> str:
    cleaned = expr.replace("×", "*").replace("÷", "/").replace("−", "-").strip()
    if not cleaned:
        return ""
    tree = ast.parse(cleaned, mode="eval")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPS:
            return SAFE_OPS[type(node.op)](_eval(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("Cannot divide by zero")
            return SAFE_OPS[type(node.op)](left, right)
        raise ValueError("Invalid expression")

    result = _eval(tree)
    if isinstance(result, float) and result.is_integer():
        return str(int(result))
    return f"{result:.10g}"


class CalculatorLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=12, spacing=10, **kwargs)

        self.display = TextInput(
            text="",
            readonly=True,
            multiline=False,
            halign="right",
            font_size="42sp",
            size_hint_y=0.22,
            background_color=(0.12, 0.13, 0.16, 1),
            foreground_color=(1, 1, 1, 1),
        )
        self.add_widget(self.display)

        buttons = [
            ["C", "⌫", "÷", "×"],
            ["7", "8", "9", "−"],
            ["4", "5", "6", "+"],
            ["1", "2", "3", "="],
            ["0", ".", "", ""],
        ]

        grid = GridLayout(cols=4, spacing=10, size_hint_y=0.78)
        for row in buttons:
            for label in row:
                if not label:
                    grid.add_widget(BoxLayout())
                    continue
                btn = Button(
                    text=label,
                    font_size="28sp",
                    background_normal="",
                    background_color=self._button_color(label),
                )
                btn.bind(on_press=self.on_button_press)
                grid.add_widget(btn)

        self.add_widget(grid)
        self.reset_on_next_input = False

    @staticmethod
    def _button_color(label: str):
        if label in {"C", "⌫"}:
            return (0.35, 0.22, 0.24, 1)
        if label in {"÷", "×", "−", "+", "="}:
            return (0.92, 0.52, 0.14, 1)
        return (0.22, 0.24, 0.29, 1)

    def on_button_press(self, instance):
        label = instance.text
        current = self.display.text

        if label == "C":
            self.display.text = ""
            self.reset_on_next_input = False
            return

        if label == "⌫":
            self.display.text = current[:-1]
            self.reset_on_next_input = False
            return

        if label == "=":
            try:
                self.display.text = safe_eval(current)
            except ZeroDivisionError:
                self.display.text = "Error: /0"
            except Exception:
                self.display.text = "Error"
            self.reset_on_next_input = True
            return

        if self.reset_on_next_input and label not in {"÷", "×", "−", "+"}:
            current = ""
        self.reset_on_next_input = False

        if current.startswith("Error"):
            current = ""

        self.display.text = current + label


class CalculatorApp(App):
    def build(self):
        Window.clearcolor = (0.08, 0.09, 0.11, 1)
        self.title = "Calculator"
        return CalculatorLayout()


if __name__ == "__main__":
    CalculatorApp().run()
