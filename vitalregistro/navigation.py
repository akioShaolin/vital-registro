"""Screen history, independent of Kivy and Android."""

class Navigation:
    def __init__(self):
        self.stack = ["home"]

    @property
    def current(self):
        return self.stack[-1]

    def visit(self, screen):
        if screen in self.stack:
            self.stack = self.stack[:self.stack.index(screen) + 1]
        else:
            self.stack.append(screen)
        return self.current

    def back(self):
        if len(self.stack) > 1:
            self.stack.pop()
        return self.current

    def saved(self):
        # A completed form/type flow is never a back destination.
        self.stack = [s for s in self.stack if s not in ("form", "type")]
        return self.visit("history")
