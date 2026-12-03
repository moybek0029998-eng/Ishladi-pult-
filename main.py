from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform

ADDR = 0x08
FREQ = 38000

# Decimal command numbers supplied/tested by the user, converted to hex.
KNOWN = {
    0: "0", 1: "1", 2: "2", 3: "3", 4: "4",
    5: "5", 6: "6", 7: "7", 8: "8", 9: "9",
    10: "Pastki chiziq",
    11: "Power",
    12: "Menyu",
    16: "Orqaga",
    18: "Ovoz -",
    19: "Ovoz +",
    20: "Mute",
    22: "TV / DTV / HDMI",
    24: "Cloud TV",
    68: "Oxirgi kanal",
    71: "Ilovalar menyusi",
    73: "EPG",
    86: "Radio",
    87: "OK (taxminiy)",
    93: "USB",
}

def nec_pattern(addr, cmd):
    bits = []
    for value in (addr, addr ^ 0xFF, cmd, cmd ^ 0xFF):
        for bit in range(8):
            bits.append((value >> bit) & 1)
    pattern = [9000, 4500]
    for bit in bits:
        pattern.extend([560, 1690 if bit else 560])
    pattern.append(560)
    return pattern

class RemoteRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", spacing=6, padding=8, **kwargs)
        self.status = Label(
            text="UNIVERSAL REMOTE  |  IR manzil: 0x08",
            size_hint_y=None, height=48
        )
        self.add_widget(self.status)
        self.add_widget(Label(
            text="Tugmani bir marta bosing. Noma'lum kodlarni ehtiyotkorlik bilan sinang.",
            size_hint_y=None, height=52
        ))

        scroll = ScrollView()
        grid = GridLayout(cols=3, spacing=5, padding=4, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        for cmd in range(256):
            name = KNOWN.get(cmd, "Noma'lum")
            button = Button(
                text=f"{name}\n{cmd}  (0x{cmd:02X})",
                size_hint_y=None,
                height=76,
                font_size="13sp"
            )
            button.bind(on_release=lambda instance, c=cmd, n=name: self.send_code(c, n))
            grid.add_widget(button)

        scroll.add_widget(grid)
        self.add_widget(scroll)

    def send_code(self, cmd, name):
        if platform != "android":
            self.status.text = "IR signal faqat Android telefonda yuboriladi"
            return
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Context = autoclass("android.content.Context")
            IntArray = autoclass("[I")

            activity = PythonActivity.mActivity
            manager = activity.getSystemService(Context.CONSUMER_IR_SERVICE)

            if manager is None or not manager.hasIrEmitter():
                self.status.text = "Telefonda IR uzatgich topilmadi"
                return

            pattern = nec_pattern(ADDR, cmd)
            java_pattern = IntArray(len(pattern))
            for i, value in enumerate(pattern):
                java_pattern[i] = int(value)

            manager.transmit(FREQ, java_pattern)
            self.status.text = f"Yuborildi: {name} | CMD {cmd} (0x{cmd:02X})"
        except Exception as exc:
            self.status.text = f"IR xatosi: {str(exc)[:110]}"

class UniversalRemoteApp(App):
    def build(self):
        self.title = "Universal Remote"
        return RemoteRoot()

if __name__ == "__main__":
    UniversalRemoteApp().run()
