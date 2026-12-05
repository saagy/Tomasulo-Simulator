"""Runnable starter window; Member 6 adds config editing and full visualization."""
from dataclasses import fields
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from simulator.config import SimulationConfig
from simulator.engine import create_engine
from simulator.models import Program, SimulationMode
from simulator.control.parser import ParseError, parse_file


class SimulatorApp:
    def __init__(self, root: tk.Tk, program: Program, mode: SimulationMode):
        self.root = root
        self.program = program
        self.config = SimulationConfig()
        self.mode = tk.StringVar(value=mode.value)
        self.running = False
        self.engine = create_engine(mode, program, self.config)
        root.title("Tomasulo Simulator | CSEN 702")
        root.geometry("1100x720")
        toolbar = ttk.Frame(root, padding=10)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="Load assembly", command=self.load).pack(side="left", padx=3)
        selection = ttk.Combobox(toolbar, textvariable=self.mode, state="readonly", width=12,
                                 values=[m.value for m in SimulationMode])
        selection.pack(side="left", padx=8)
        selection.bind("<<ComboboxSelected>>", lambda event: self.reset())
        for label, command in (("Next Cycle", self.step), ("Run", self.run),
                               ("Stop", self.stop), ("Reset", self.reset)):
            ttk.Button(toolbar, text=label, command=command).pack(side="left", padx=3)
        self.status = tk.StringVar()
        ttk.Label(root, textvariable=self.status, padding=8).pack(fill="x")
        ttk.Label(root, text="Starter: file loading and initial snapshots work. Engine cycles and configuration editing are team tasks.",
                  padding=8).pack(fill="x")
        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)
        self.views: dict[str, tk.Text] = {}
        for name in ("Instructions", "Registers", "Stations", "Buffers", "Cache / Memory", "Control", "Configuration"):
            frame = ttk.Frame(self.tabs)
            self.tabs.add(frame, text=name)
            view = tk.Text(frame, wrap="none", font=("Consolas", 10))
            scrollbar = ttk.Scrollbar(frame, orient="vertical", command=view.yview)
            view.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
            view.pack(fill="both", expand=True)
            self.views[name] = view
        self.render()

    def set_text(self, name: str, text: str) -> None:
        widget = self.views[name]
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def render(self) -> None:
        state = self.engine.snapshot()
        self.status.set(f"Mode: {state.mode.value}    Cycle: {state.cycle}    PC: {state.pc}    Halted: {state.halted}")
        self.set_text("Instructions", "\n".join(f"{i.index:3}  {i.text}" for i in self.program.instructions)
                      + "\n\nTiming:\n" + "\n".join(str(row) for row in state.instruction_status))
        self.set_text("Registers", "Integer (value / Qi)\n" + "\n".join(
            f"{r.name:4} {r.value!s:16} {r.qi or '-'}" for r in state.integer_registers.values())
            + "\n\nFloating (value / Qi)\n" + "\n".join(
            f"{r.name:4} {r.value!s:16} {r.qi or '-'}" for r in state.floating_registers.values()))
        self.set_text("Stations", "\n".join(str(row) for row in state.stations))
        self.set_text("Buffers", "Loads\n" + "\n".join(str(row) for row in state.load_buffers)
                      + "\n\nStores\n" + "\n".join(str(row) for row in state.store_buffers))
        self.set_text("Cache / Memory", "Cache\n" + "\n".join(str(row) for row in state.cache)
                      + "\n\nMemory (byte addresses, hexadecimal bytes)\n" + "\n".join(
            f"{i:04x}: {state.memory[i:i + 16].hex(' ')}" for i in range(0, len(state.memory), 16)))
        self.set_text("Control", f"Queue (static indices): {state.instruction_queue}\n"
                      f"Pipeline: {state.pipeline_stages}\nPredictor: {state.predictor}\n"
                      f"Branch: {state.pending_branch}\nCDB: {state.cdb}\n\n" + "\n".join(state.events))
        self.set_text("Configuration", "Read-only defaults; editable inputs belong to Member 6.\n\n"
                      + "\n".join(f"{f.name}: {getattr(self.config, f.name)}" for f in fields(self.config)))

    def load(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Assembly / text", "*.asm *.txt"), ("All files", "*.*")])
        if path:
            try:
                program = parse_file(path)
            except (OSError, ParseError) as exc:
                messagebox.showerror("Cannot load program", str(exc))
                return
            self.program = program
            self.reset()

    def reset(self) -> None:
        self.stop()
        self.engine = create_engine(self.mode.get(), self.program, self.config)
        self.render()

    def step(self) -> bool:
        try:
            self.engine.stepCycle()
        except NotImplementedError as exc:
            self.stop()
            messagebox.showinfo("Implementation task pending", str(exc))
            return False
        self.render()
        return not self.engine.snapshot().halted

    def run(self) -> None:
        if not self.running:
            self.running = True
            self.tick()

    def tick(self) -> None:
        self._timer = None
        if self.running and self.step():
            self._timer = self.root.after(150, self.tick)
        else:
            self.running = False

    def stop(self) -> None:
        self.running = False
        timer = getattr(self, "_timer", None)
        if timer is not None:
            self.root.after_cancel(timer)
            self._timer = None


def launch(program: Program, mode: SimulationMode = SimulationMode.TOMASULO) -> None:
    root = tk.Tk()
    SimulatorApp(root, program, mode)
    root.mainloop()
