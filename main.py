from kivy.app import App
from kivy.clock import Clock
from kivy.utils import platform
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.uix.switch import Switch
from plyer import battery, notification

class HealthMonitorApp(App):
    def build(self):
        self.alerted = {"bat": False, "ram": False}
        root = BoxLayout(orientation="vertical", padding=30, spacing=15)
        root.add_widget(Label(text="Mobile Health Monitor", font_size="24sp", bold=True))
        self.bat_label = Label(text="Battery: ...", font_size="18sp")
        self.ram_label = Label(text="RAM Usage: ...", font_size="18sp")
        root.add_widget(self.bat_label)
        root.add_widget(self.ram_label)

        row = BoxLayout(size_hint_y=None, height=50)
        row.add_widget(Label(text="Enable Alerts:"))
        self.alert_switch = Switch(active=True)
        row.add_widget(self.alert_switch)
        root.add_widget(row)

        self.bat_slider = self._slider(root, "Low Battery Alert Threshold", "bat", 5, 90, 20)
        self.ram_slider = self._slider(root, "High RAM Alert Threshold", "ram", 50, 95, 85)

        Clock.schedule_once(self.update_stats, 0)
        Clock.schedule_interval(self.update_stats, 5)
        return root

    def _slider(self, root, text, key, lo, hi, val):
        lbl = Label(text=f"{text}: {val}%")
        s = Slider(min=lo, max=hi, value=val, step=5)
        def on_val(_, v):
            lbl.text = f"{text}: {int(v)}%"
            self.alerted[key] = False
        s.bind(value=on_val)
        root.add_widget(lbl)
        root.add_widget(s)
        return s

    def on_start(self):
        if platform == "android":
            try:
                from android.permissions import request_permissions
                request_permissions(["android.permission.POST_NOTIFICATIONS"])
            except Exception:
                pass

    def ram_usage(self):
        try:
            m = {}
            with open("/proc/meminfo") as f:
                for line in f:
                    k, v = line.split(":")
                    m[k] = int(v.split()[0])
                    if "MemAvailable" in m:
                        break
            total = m.get("MemTotal", 1)
            return round((total - m.get("MemAvailable", m.get("MemFree", 0))) / total * 100, 1)
        except Exception:
            return 0.0

    def notify(self, key, title, msg):
        if not self.alerted[key]:
            try:
                notification.notify(title=title, message=msg, app_name="Health Monitor")
            except Exception:
                pass
            self.alerted[key] = True

    def update_stats(self, dt):
        try:
            st = battery.status or {}
        except Exception:
            st = {}
        bat = st.get("percentage", 0)
        chg = st.get("isCharging", False)
        ram = self.ram_usage()
        self.bat_label.text = f"Battery: {bat}% ({'Charging' if chg else 'Discharging'})"
        self.ram_label.text = f"RAM Usage: {ram}%"
        if not self.alert_switch.active:
            return
        if bat <= self.bat_slider.value and not chg:
            self.notify("bat", "Low Battery Warning", f"Battery dropped to {bat}%!")
        elif bat > self.bat_slider.value:
            self.alerted["bat"] = False
        if ram >= self.ram_slider.value:
            self.notify("ram", "High Memory Warning", f"RAM usage reached {ram}%!")
        elif ram < self.ram_slider.value:
            self.alerted["ram"] = False

if __name__ == "__main__":
    HealthMonitorApp().run()
