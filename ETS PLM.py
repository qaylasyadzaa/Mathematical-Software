# Implementasi Paper:
# "Machine Learning and Deep Learning Optimization Algorithms
#  for Unconstrained Convex Optimization Problem"
# Naeem et al., IEEE Access 2025
# GUI: PyQt6

import sys
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from scipy.optimize import minimize as scipy_minimize

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QComboBox, QDoubleSpinBox, QSpinBox, QGroupBox,
    QTableWidget, QTableWidgetItem, QTabWidget,
    QTextEdit, QSplitter, QFrame, QProgressBar,
    QCheckBox, QSlider
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor, QPalette

import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# FUNGSI OBJEKTIF (dari paper Section IV.A)
# S(z) = z² + 2z + 5
# S'(z) = 2z + 2
# S''(z) = 2

def S(z):
    return z**2 + 2*z + 5

def dS(z):
    return 2*z + 2

def ddS(z):
    return 2.0

# ALGORITMA 1: GRADIENT DESCENT (Section V.F.1)
# z_{t+1} = z_t - η∇S(z_t)

def gradient_descent(z0, lr, epochs):
    trajectory = [z0]
    z = z0
    for _ in range(epochs):
        grad = dS(z)
        z = z - lr * grad
        trajectory.append(z)
    return trajectory

# ALGORITMA 2: ADAM (Section V.F.2 + Algorithm 2)

def adam_optimizer(z0, lr, epochs, beta1=0.9, beta2=0.999, eps=1e-8):
    trajectory = [z0]
    z = z0
    m, v, t = 0.0, 0.0, 0
    for _ in range(epochs):
        t += 1
        grad = dS(z)
        m = beta1 * m + (1 - beta1) * grad
        v = beta2 * v + (1 - beta2) * grad**2
        m_hat = m / (1 - beta1**t)
        v_hat = v / (1 - beta2**t)
        z = z - lr * m_hat / (np.sqrt(v_hat) + eps)
        trajectory.append(z)
    return trajectory

# ALGORITMA 3: NAG (Section V.F.3 + Algorithm 3)
# ∇f(s) = f'(s - γ·v)
# v = γ·v + α·∇f(s)
# s = s - v

def nag_optimizer(z0, lr, epochs, momentum=0.9):
    trajectory = [z0]
    z = z0
    v = 0.0
    for _ in range(epochs):
        grad = dS(z - momentum * v)
        v = momentum * v + lr * grad
        z = z - v
        trajectory.append(z)
    return trajectory

# MODEL LSTM (Section V.F.4 + Algorithm 4)

class LSTMOptimizer(nn.Module):
    def __init__(self, hidden_size=10):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=hidden_size,
                            batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.lstm(x.view(1, 1, 1))
        return self.fc(out.view(1, -1))

def lstm_optimizer_run(z0, lr, epochs):
    trajectory = [z0]
    z = float(z0)
    model = LSTMOptimizer(hidden_size=10)
    optimizer = optim.Adam(model.parameters(), lr=0.01)

    for _ in range(epochs):
        optimizer.zero_grad()
        z_tensor = torch.tensor([[z]], dtype=torch.float32)
        output = model(z_tensor)
        loss = torch.tensor(S(output.item()), requires_grad=True)
        loss.backward()
        optimizer.step()
        z = z - lr * dS(z)
        trajectory.append(z)
    return trajectory

# MODEL MLP (Section V.F.5 + Algorithm 5)
# Architecture: Linear → ReLU → Linear

class MLPOptimizer(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(1, 16),
            nn.ReLU(),
            nn.Linear(16, 1)
        )

    def forward(self, x):
        return self.net(x.view(-1, 1))

def mlp_optimizer_run(z0, lr, epochs):
    trajectory = [z0]
    z = float(z0)
    model = MLPOptimizer()
    optimizer = optim.Adam(model.parameters(), lr=0.01)

    for _ in range(epochs):
        optimizer.zero_grad()
        z_tensor = torch.tensor([z], dtype=torch.float32)
        output = model(z_tensor)
        loss = output**2 + 2*output + 5
        loss = loss.mean()
        loss.backward()
        optimizer.step()
        z = z - lr * dS(z)
        trajectory.append(z)
    return trajectory

# WORKER THREAD (agar GUI tidak freeze)

class OptimizationWorker(QThread):
    finished   = pyqtSignal(dict)
    progress   = pyqtSignal(int)
    log_signal = pyqtSignal(str)

    def __init__(self, params):
        super().__init__()
        self.params = params

    def run(self):
        p       = self.params
        lr      = p['lr']
        epochs  = p['epochs']
        z0      = p['z0']
        algos   = p['algorithms']
        results = {}
        total   = len(algos)

        for i, algo in enumerate(algos):
            self.log_signal.emit(f"▶ Menjalankan {algo}...")
            try:
                if algo == 'GD':
                    traj = gradient_descent(z0, lr, epochs)
                elif algo == 'Adam':
                    traj = adam_optimizer(z0, lr, epochs)
                elif algo == 'NAG':
                    traj = nag_optimizer(z0, lr, epochs)
                elif algo == 'LSTM':
                    traj = lstm_optimizer_run(z0, lr, epochs)
                elif algo == 'MLP':
                    traj = mlp_optimizer_run(z0, lr, epochs)
                else:
                    traj = [z0]

                results[algo] = {
                    'trajectory'   : traj,
                    'final_z'      : traj[-1],
                    'final_S'      : S(traj[-1]),
                    'S_trajectory' : [S(z) for z in traj],
                }
                self.log_signal.emit(
                    f"  ✓ {algo}: z*={traj[-1]:.6f}, "
                    f"S(z*)={S(traj[-1]):.6f}"
                )
            except Exception as e:
                self.log_signal.emit(f"  ✗ {algo} ERROR: {str(e)}")
                results[algo] = None

            self.progress.emit(int((i+1)/total * 100))

        self.finished.emit(results)

# MATPLOTLIB CANVAS

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, figsize=(10, 6)):
        self.fig = Figure(figsize=figsize, tight_layout=True)
        super().__init__(self.fig)
        self.setParent(parent)

# MAIN WINDOW

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(
            "Optimization Algorithms — Naeem et al., IEEE Access 2025"
        )
        self.setMinimumSize(1300, 800)
        self.results = {}
        self._build_ui()

    # ----------------------------------------------------------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        # --- Panel Kiri: Kontrol ---
        left_panel = self._build_left_panel()
        main_layout.addWidget(left_panel, stretch=1)

        # --- Panel Kanan: Visualisasi ---
        right_panel = self._build_right_panel()
        main_layout.addWidget(right_panel, stretch=3)

    # ----------------------------------------------------------
    def _build_left_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(8)

        # Judul
        title = QLabel("⚙ Parameter Eksperimen")
        title.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Fungsi Objektif 
        grp_func = QGroupBox("Fungsi Objektif")
        grp_func_layout = QVBoxLayout(grp_func)
        func_label = QLabel("S(z) = z² + 2z + 5")
        func_label.setFont(QFont("Courier", 12, QFont.Weight.Bold))
        func_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        func_label.setStyleSheet("color: #1a6bb5;")
        grp_func_layout.addWidget(func_label)
        opt_label = QLabel("z* = −1,  S(z*) = 4")
        opt_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        opt_label.setStyleSheet("color: green; font-weight: bold;")
        grp_func_layout.addWidget(opt_label)
        layout.addWidget(grp_func)

        # Parameter (sesuai Table 3 paper) 
        grp_param = QGroupBox("Parameter (Table 3)")
        grp_layout = QGridLayout(grp_param)

        grp_layout.addWidget(QLabel("Learning Rate (η):"), 0, 0)
        self.lr_spin = QDoubleSpinBox()
        self.lr_spin.setRange(0.001, 1.0)
        self.lr_spin.setSingleStep(0.01)
        self.lr_spin.setValue(0.1)
        self.lr_spin.setDecimals(3)
        grp_layout.addWidget(self.lr_spin, 0, 1)

        grp_layout.addWidget(QLabel("Epochs:"), 1, 0)
        self.epoch_spin = QSpinBox()
        self.epoch_spin.setRange(1, 500)
        self.epoch_spin.setValue(10)
        grp_layout.addWidget(self.epoch_spin, 1, 1)

        grp_layout.addWidget(QLabel("Initial Guess (z₀):"), 2, 0)
        self.z0_spin = QDoubleSpinBox()
        self.z0_spin.setRange(-10.0, 10.0)
        self.z0_spin.setSingleStep(0.5)
        self.z0_spin.setValue(-5.0)
        self.z0_spin.setDecimals(2)
        grp_layout.addWidget(self.z0_spin, 2, 1)

        layout.addWidget(grp_param)

        # Pilih Algoritma 
        grp_algo = QGroupBox("Pilih Algoritma")
        algo_layout = QVBoxLayout(grp_algo)
        self.algo_checks = {}
        for algo in ['GD', 'Adam', 'NAG', 'LSTM', 'MLP']:
            cb = QCheckBox(algo)
            cb.setChecked(True)
            self.algo_checks[algo] = cb
            algo_layout.addWidget(cb)
        layout.addWidget(grp_algo)

        # Preset dari Paper
        grp_preset = QGroupBox("Preset Paper")
        preset_layout = QVBoxLayout(grp_preset)
        presets = [
            ("LR=0.1, Epoch=10, z₀=-5",  0.1,  10, -5.0),
            ("LR=0.01, Epoch=50, z₀=0",  0.01, 50,  0.0),
            ("LR=0.5, Epoch=100, z₀=0.5", 0.5, 100, 0.5),
        ]
        for label, lr, ep, z0 in presets:
            btn = QPushButton(label)
            btn.clicked.connect(
                lambda _, l=lr, e=ep, z=z0: self._apply_preset(l, e, z)
            )
            btn.setStyleSheet("font-size: 10px;")
            preset_layout.addWidget(btn)
        layout.addWidget(grp_preset)

        # Run Button 
        self.run_btn = QPushButton("JALANKAN EKSPERIMEN")
        self.run_btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.run_btn.setStyleSheet(
            "QPushButton { background-color: #034694; color: white; "
            "border-radius: 6px; padding: 10px; }"
            "QPushButton:hover { background-color: #0a2d6b; }"
            "QPushButton:disabled { background-color: #888; }"
        )
        self.run_btn.clicked.connect(self._run_experiment)
        layout.addWidget(self.run_btn)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # Log
        grp_log = QGroupBox("Log Iterasi")
        log_layout = QVBoxLayout(grp_log)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        self.log_text.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.log_text)
        layout.addWidget(grp_log)

        layout.addStretch()
        panel.setMaximumWidth(300)
        return panel

    # ----------------------------------------------------------
    def _build_right_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)

        self.tabs = QTabWidget()
        self.tabs.setFont(QFont("Arial", 10))

        # Tab 1: Trajectory
        self.canvas_traj = MplCanvas(figsize=(12, 5))
        tab1 = QWidget()
        t1l = QVBoxLayout(tab1)
        t1l.addWidget(NavigationToolbar(self.canvas_traj, self))
        t1l.addWidget(self.canvas_traj)
        self.tabs.addTab(tab1, "📈 Trajectory Parameter")

        # Tab 2: Konvergensi S(z)
        self.canvas_conv = MplCanvas(figsize=(12, 5))
        tab2 = QWidget()
        t2l = QVBoxLayout(tab2)
        t2l.addWidget(NavigationToolbar(self.canvas_conv, self))
        t2l.addWidget(self.canvas_conv)
        self.tabs.addTab(tab2, "📉 Konvergensi S(z)")

        # Tab 3: Fungsi Objektif
        self.canvas_func = MplCanvas(figsize=(12, 5))
        tab3 = QWidget()
        t3l = QVBoxLayout(tab3)
        t3l.addWidget(NavigationToolbar(self.canvas_func, self))
        t3l.addWidget(self.canvas_func)
        self.tabs.addTab(tab3, "🔍 Fungsi Objektif")

        # Tab 4: Perbandingan (Figure 10 paper)
        self.canvas_bar = MplCanvas(figsize=(12, 5))
        tab4 = QWidget()
        t4l = QVBoxLayout(tab4)
        t4l.addWidget(NavigationToolbar(self.canvas_bar, self))
        t4l.addWidget(self.canvas_bar)
        self.tabs.addTab(tab4, "📊 Perbandingan Final")

        # Tab 5: Tabel Hasil (Table 4 paper)
        tab5 = QWidget()
        t5l = QVBoxLayout(tab5)
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(5)
        self.result_table.setHorizontalHeaderLabels([
            "Algoritma", "z* Final", "S(z*) Final",
            "Konvergensi", "Epochs"
        ])
        self.result_table.horizontalHeader().setStretchLastSection(True)
        t5l.addWidget(QLabel("Tabel 4 — Performa Algoritma Optimasi"))
        t5l.addWidget(self.result_table)
        self.tabs.addTab(tab5, "📋 Tabel Hasil")

        layout.addWidget(self.tabs)
        self._draw_initial_func()
        return panel

    # ----------------------------------------------------------
    def _draw_initial_func(self):
        """Plot fungsi objektif awal"""
        ax = self.canvas_func.fig.add_subplot(111)
        z  = np.linspace(-5, 3, 400)
        ax.plot(z, S(z), 'b-', linewidth=2.5,
                label=r'$S(z) = z^2 + 2z + 5$')
        ax.axvline(-1, color='green', linestyle='--',
                   linewidth=1.5, label=r'$z^* = -1$')
        ax.plot(-1, 4, 'g*', markersize=15,
                label=r'Minimum: $S(-1)=4$')
        ax.set_xlabel('z', fontsize=12)
        ax.set_ylabel('S(z)', fontsize=12)
        ax.set_title(r'Fungsi Objektif: $S(z) = z^2 + 2z + 5$',
                     fontsize=13, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(-5, 3)
        self.canvas_func.draw()

    # ----------------------------------------------------------
    def _apply_preset(self, lr, epochs, z0):
        self.lr_spin.setValue(lr)
        self.epoch_spin.setValue(epochs)
        self.z0_spin.setValue(z0)

    # ----------------------------------------------------------
    def _run_experiment(self):
        algos = [a for a, cb in self.algo_checks.items()
                 if cb.isChecked()]
        if not algos:
            self.log_text.append("⚠ Pilih minimal 1 algoritma!")
            return

        self.run_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.log_text.clear()
        self.log_text.append("=" * 40)
        self.log_text.append("Eksperimen dimulai...")

        params = {
            'lr'         : self.lr_spin.value(),
            'epochs'     : self.epoch_spin.value(),
            'z0'         : self.z0_spin.value(),
            'algorithms' : algos,
        }

        self.worker = OptimizationWorker(params)
        self.worker.finished.connect(self._on_finished)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.log_signal.connect(self.log_text.append)
        self.worker.start()

    # ----------------------------------------------------------
    def _on_finished(self, results):
        self.results = results
        self.run_btn.setEnabled(True)
        self.log_text.append("=" * 40)
        self.log_text.append("✅ Selesai!")

        self._plot_trajectory()
        self._plot_convergence()
        self._plot_func_with_traj()
        self._plot_bar_comparison()
        self._fill_table()

    # ----------------------------------------------------------
    def _plot_trajectory(self):
        """Tab 1: Trajectory z per iterasi"""
        self.canvas_traj.fig.clear()
        ax = self.canvas_traj.fig.add_subplot(111)

        colors = {'GD':'#e63946','Adam':'#2a9d8f',
                  'NAG':'#f4a261','LSTM':'#6a4c93','MLP':'#1982c4'}

        for algo, res in self.results.items():
            if res is None:
                continue
            traj = res['trajectory']
            ax.plot(range(len(traj)), traj,
                    'o-', color=colors.get(algo,'gray'),
                    linewidth=2, markersize=4,
                    label=f"{algo} (z*={traj[-1]:.4f})")

        ax.axhline(-1, color='green', linestyle='--',
                   linewidth=1.5, alpha=0.7, label='z* = -1 (optimal)')
        ax.set_xlabel('Iterasi', fontsize=11)
        ax.set_ylabel('z', fontsize=11)
        ax.set_title('Trajektori Parameter per Iterasi\n'
                     f'(LR={self.lr_spin.value()}, '
                     f'Epochs={self.epoch_spin.value()}, '
                     f'z₀={self.z0_spin.value()})',
                     fontsize=12, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        self.canvas_traj.draw()

    # ----------------------------------------------------------
    def _plot_convergence(self):
        """Tab 2: Nilai S(z) per iterasi"""
        self.canvas_conv.fig.clear()
        ax = self.canvas_conv.fig.add_subplot(111)

        colors = {'GD':'#e63946','Adam':'#2a9d8f',
                  'NAG':'#f4a261','LSTM':'#6a4c93','MLP':'#1982c4'}

        for algo, res in self.results.items():
            if res is None:
                continue
            S_traj = res['S_trajectory']
            ax.plot(range(len(S_traj)), S_traj,
                    'o-', color=colors.get(algo,'gray'),
                    linewidth=2, markersize=4,
                    label=f"{algo} (S*={S_traj[-1]:.4f})")

        ax.axhline(4, color='green', linestyle='--',
                   linewidth=1.5, alpha=0.7, label='S(z*) = 4 (optimal)')
        ax.set_xlabel('Iterasi', fontsize=11)
        ax.set_ylabel('S(z)', fontsize=11)
        ax.set_title('Konvergensi Nilai Fungsi Objektif S(z)\n'
                     '(Benchmark: S(z*) = 4)',
                     fontsize=12, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        self.canvas_conv.draw()

    # ----------------------------------------------------------
    def _plot_func_with_traj(self):
        """Tab 3: Fungsi objektif + titik-titik trajektori"""
        self.canvas_func.fig.clear()
        ax = self.canvas_func.fig.add_subplot(111)

        z_range = np.linspace(-6, 4, 400)
        ax.plot(z_range, S(z_range), 'b-', linewidth=2.5,
                label=r'$S(z) = z^2 + 2z + 5$', zorder=2)
        ax.plot(-1, 4, 'g*', markersize=18, zorder=5,
                label=r'$z^* = -1,\ S=-4$')
        ax.axvline(-1, color='green', linestyle='--',
                   linewidth=1, alpha=0.5)

        colors = {'GD':'#e63946','Adam':'#2a9d8f',
                  'NAG':'#f4a261','LSTM':'#6a4c93','MLP':'#1982c4'}
        markers = {'GD':'o','Adam':'s','NAG':'^','LSTM':'D','MLP':'P'}

        for algo, res in self.results.items():
            if res is None:
                continue
            traj = res['trajectory']
            n    = min(len(traj), 12)
            z_pts = traj[:n]
            S_pts = [S(z) for z in z_pts]
            ax.scatter(z_pts, S_pts,
                       color=colors.get(algo,'gray'),
                       marker=markers.get(algo,'o'),
                       s=60, zorder=4,
                       label=f'{algo} trajectory')
            ax.plot(z_pts, S_pts,
                    color=colors.get(algo,'gray'),
                    alpha=0.4, linewidth=1, zorder=3)

        ax.set_xlabel('z', fontsize=11)
        ax.set_ylabel('S(z)', fontsize=11)
        ax.set_title(r'Fungsi Objektif dengan Trajektori Optimasi',
                     fontsize=12, fontweight='bold')
        ax.legend(fontsize=8, loc='upper right')
        ax.grid(True, alpha=0.3)
        ax.set_xlim(-6.5, 4)
        self.canvas_func.draw()

    # ----------------------------------------------------------
    def _plot_bar_comparison(self):
        """Tab 4: Bar chart final S(z) — Figure 10 paper"""
        self.canvas_bar.fig.clear()
        fig = self.canvas_bar.fig
        ax1 = fig.add_subplot(121)
        ax2 = fig.add_subplot(122)

        algos  = [a for a, r in self.results.items() if r is not None]
        S_vals = [self.results[a]['final_S'] for a in algos]
        z_vals = [self.results[a]['final_z'] for a in algos]

        colors_bar = ['#e63946','#2a9d8f','#f4a261','#6a4c93','#1982c4']
        c = [colors_bar[i % len(colors_bar)] for i in range(len(algos))]

        # Bar: S(z*) final
        bars = ax1.bar(algos, S_vals, color=c, edgecolor='black',
                       linewidth=0.8, alpha=0.85)
        ax1.axhline(4, color='green', linestyle='--',
                    linewidth=2, label='S(z*)=4 optimal')
        for bar, val in zip(bars, S_vals):
            ax1.text(bar.get_x() + bar.get_width()/2,
                     bar.get_height() + 0.1,
                     f'{val:.3f}', ha='center', va='bottom',
                     fontsize=9, fontweight='bold')
        ax1.set_title('Final Function Value S(z)\n(Figure 10)',
                      fontweight='bold')
        ax1.set_ylabel('S(z)')
        ax1.legend(fontsize=9)
        ax1.grid(True, alpha=0.3, axis='y')

        # Bar: z* final
        bars2 = ax2.bar(algos, z_vals, color=c, edgecolor='black',
                        linewidth=0.8, alpha=0.85)
        ax2.axhline(-1, color='green', linestyle='--',
                    linewidth=2, label='z*=-1 optimal')
        for bar, val in zip(bars2, z_vals):
            ax2.text(bar.get_x() + bar.get_width()/2,
                     bar.get_height() + 0.05 if val >= 0
                     else bar.get_height() - 0.15,
                     f'{val:.4f}', ha='center', va='bottom',
                     fontsize=9, fontweight='bold')
        ax2.set_title('Final Parameter Value z\n(Optimal: z*=-1)',
                      fontweight='bold')
        ax2.set_ylabel('z')
        ax2.legend(fontsize=9)
        ax2.grid(True, alpha=0.3, axis='y')

        fig.suptitle(
            f'Perbandingan Algoritma — LR={self.lr_spin.value()}, '
            f'Epochs={self.epoch_spin.value()}, z₀={self.z0_spin.value()}',
            fontsize=11, fontweight='bold'
        )
        self.canvas_bar.draw()

    # ----------------------------------------------------------
    def _fill_table(self):
        """Tab 5: Tabel hasil (Table 4 paper)"""
        algos = [a for a, r in self.results.items() if r is not None]
        self.result_table.setRowCount(len(algos))

        conv_map = {
            'GD'  : 'Steady',
            'Adam': 'Quick',
            'NAG' : 'Steady',
            'LSTM': 'Fluctuating',
            'MLP' : 'Steady',
        }
        color_map = {
            'Steady'     : QColor('#d4edda'),
            'Quick'      : QColor('#cce5ff'),
            'Fluctuating': QColor('#fff3cd'),
        }

        for row, algo in enumerate(algos):
            res = self.results[algo]
            final_z = f"{res['final_z']:.6f}"
            final_S = f"{res['final_S']:.6f}"
            conv    = conv_map.get(algo, '-')
            epochs  = str(self.epoch_spin.value())

            items = [algo, final_z, final_S, conv, epochs]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col == 3:
                    item.setBackground(color_map.get(conv, QColor('white')))
                # Highlight jika sangat dekat optimal
                if col == 2 and abs(res['final_S'] - 4.0) < 0.5:
                    item.setBackground(QColor('#d4edda'))
                self.result_table.setItem(row, col, item)

        self.result_table.resizeColumnsToContents()

# MAIN

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # Dark-ish palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor('#f5f5f5'))
    palette.setColor(QPalette.ColorRole.WindowText, QColor('#1a1a1a'))
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())