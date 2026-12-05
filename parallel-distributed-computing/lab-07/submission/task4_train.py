"""ЛР7, завдання 4: паралельне навчання MLP у PyTorch (потоки CPU, DataLoader workers, MPS)."""
import csv
import os
import statistics
import time

import torch
import torch.nn as nn
import numpy as np
from torch.utils.data import DataLoader, Dataset
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, D, BATCH, EPOCHS = 100_000, 64, 256, 3


def make_data(seed=42):
    g = torch.Generator().manual_seed(seed)
    X = torch.randn(N, D, generator=g)
    W = torch.randn(D, 16, generator=g)
    v = torch.randn(16, generator=g)
    y = ((torch.tanh(X @ W) @ v + 0.3 * torch.randn(N, generator=g)) > 0).long()
    return X, y


class NumpyDataset(Dataset):
    """Датасет на numpy-масивах: у воркерах вибірки пересилаються як numpy через pickle.
    (Стандартна передача тензорів через torch_shm_manager на цій машині недоступна:
    у файлу немає прав на виконання, тому batch збирається в numpy і перетворюється на тензор у головному процесі.)"""

    def __init__(self, X, y):
        self.X, self.y = X.numpy(), y.numpy()

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        return self.X[i], self.y[i]


def np_collate(batch):
    return np.stack([b[0] for b in batch]), np.array([b[1] for b in batch])


def make_model():
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(D, 512), nn.ReLU(), nn.Linear(512, 512), nn.ReLU(), nn.Linear(512, 2))


def train(X, y, threads, workers, device="cpu", label=""):
    torch.set_num_threads(threads)
    model = make_model().to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()
    if workers is None:  # без DataLoader: зрізи тензора з пам'яті
        def batches():
            perm = torch.randperm(N)
            for i in range(0, N, BATCH):
                idx = perm[i:i + BATCH]
                yield X[idx], y[idx]
    else:
        dl = DataLoader(NumpyDataset(X, y), batch_size=BATCH, shuffle=True, num_workers=workers,
                        collate_fn=np_collate)
        batches = lambda: ((torch.from_numpy(a), torch.from_numpy(b)) for a, b in dl)
    times = []
    for ep in range(1, EPOCHS + 1):
        if device == "mps":
            torch.mps.synchronize()
        t0 = time.perf_counter()
        tot, correct, seen = 0.0, 0, 0
        for xb, yb in batches():
            xb, yb = xb.to(device), yb.to(device)
            opt.zero_grad()
            out = model(xb)
            loss = loss_fn(out, yb)
            loss.backward()
            opt.step()
            tot += loss.item() * len(yb)
            correct += (out.argmax(1) == yb).sum().item()
            seen += len(yb)
        if device == "mps":
            torch.mps.synchronize()
        times.append(time.perf_counter() - t0)
        print(f"  [{label}] епоха {ep}: loss = {tot / seen:.4f}, accuracy = {correct / seen:.4f}, час = {times[-1]:.2f} с")
    med = statistics.median(times)
    print(f"  [{label}] медіана часу епохи: {med:.2f} с")
    return med


def main():
    cpu = os.cpu_count()
    print(f"torch {torch.__version__}, os.cpu_count() = {cpu}, MPS доступний: {torch.backends.mps.is_available()}")
    print(f"датасет {N}x{D}, batch = {BATCH}, епох = {EPOCHS}, модель MLP 64-512-512-2")
    X, y = make_data()
    res = []
    print("\n1) Внутрішньоопераційний паралелізм (тензори без DataLoader)")
    t1 = train(X, y, 1, None, label="threads=1")
    res.append(("CPU\n1 потік", t1))
    for th in (4, 8, cpu):
        tn = train(X, y, th, None, label=f"threads={th}")
        res.append((f"CPU\n{th} потоків", tn))
    print("\n2) DataLoader (NumpyDataset), потоків torch = 1 (щоб відокремити вплив завантаження даних)")
    d0 = train(X, y, 1, 0, label="num_workers=0")
    d4 = train(X, y, 1, 4, label="num_workers=4")
    res += [("DataLoader\nworkers=0", d0), ("DataLoader\nworkers=4", d4)]
    if torch.backends.mps.is_available():
        print("\n3) MPS (GPU Apple)")
        tm = train(X, y, cpu, None, device="mps", label="mps")
        res.append(("MPS\n(GPU)", tm))
    print("\nПідсумок (медіана часу епохи, с):")
    for n, t in res:
        print(f"  {n.replace(chr(10), ' '):28s} {t:.2f}")
    print(f"Прискорення {cpu} потоків відносно 1: {t1 / tn:.2f}x")
    print(f"DataLoader workers=4 відносно 0: {d0 / d4:.2f}x")

    with open("train_times.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["config", "median_epoch_time_s"])
        for n, t in res:
            w.writerow([n.replace("\n", " "), f"{t:.3f}"])
    plt.figure(figsize=(8, 4.5))
    bars = plt.bar([r[0] for r in res], [r[1] for r in res], color="#4c78a8")
    for b, r in zip(bars, res):
        plt.text(b.get_x() + b.get_width() / 2, r[1], f"{r[1]:.2f}", ha="center", va="bottom")
    plt.ylabel("Час епохи (медіана), с")
    plt.title("Навчання MLP: час однієї епохи")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("train_times.png", dpi=150)


if __name__ == "__main__":
    main()
