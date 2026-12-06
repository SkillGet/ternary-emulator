"""Обучение троичных перцептронов методом STE+TGD+M (momentum + annealing)."""
import math
import random


def relu_grad(x):
    """Субградиент sign() активации."""
    return 1.0 if x != 0 else 0.5


def mse_loss(y_pred, y_true):
    return (y_pred - y_true) ** 2


def ternary_round(value, threshold=0.5):
    """Округление к ближайшему триту с регулируемым порогом."""
    if value > threshold:
        return 1
    elif value < -threshold:
        return -1
    else:
        return 0


class TernaryTrainer:
    """Троичный перцептрон с momentum SGD и annealing порога."""
    
    def __init__(self, n_inputs, n_hidden, learning_rate=0.3, 
                 momentum=0.9, seed=42):
        self.n_inputs = n_inputs
        self.n_hidden = n_hidden
        self.lr = learning_rate
        self.momentum = momentum
        random.seed(seed)
        
        # Дискретные веса (только {-1, 0, +1})
        trits = (-1, 0, 1)
        self.hidden_weights = [
            tuple(random.choice(trits) for _ in range(n_inputs + 1))
            for _ in range(n_hidden)
        ]
        self.output_weight = tuple(
            random.choice(trits) for _ in range(n_hidden + 1)
        )
        
        # Непрерывные "shadow" веса для накопления импульса
        self.shadow_hidden = [
            [random.uniform(-0.5, 0.5) for _ in range(n_inputs + 1)]
            for _ in range(n_hidden)
        ]
        self.shadow_output = [
            random.uniform(-0.5, 0.5) for _ in range(n_hidden + 1)
        ]
        
        # Velocity для momentum
        self.vel_hidden = [[0.0] * (n_inputs + 1) for _ in range(n_hidden)]
        self.vel_output = [0.0] * (n_hidden + 1)
    
    def forward(self, inputs):
        biased = (1,) + tuple(inputs)
        h_values = []
        for w in self.hidden_weights:
            dot_val = sum(wi * xi for wi, xi in zip(w, biased))
            h = 1 if dot_val > 0 else (-1 if dot_val < 0 else 0)
            h_values.append(h)
        out_input = (1,) + tuple(h_values)
        dot_out = sum(wi * xi for wi, xi in zip(self.output_weight, out_input))
        y_pred = 1 if dot_out > 0 else (-1 if dot_out < 0 else 0)
        return y_pred, h_values, biased
    
    def train_epoch(self, dataset, threshold=0.5):
        total_loss = 0
        for sample, target in dataset:
            y_pred, h_vals, biased_in = self.forward(sample)
            loss = mse_loss(y_pred, target)
            total_loss += loss
            
            # --- Backprop выходного слоя ---
            delta_out = 2 * (y_pred - target) * relu_grad(y_pred)
            out_biased = (1,) + tuple(h_vals)
            
            for k in range(len(self.shadow_output)):
                grad = delta_out * out_biased[k]
                self.vel_output[k] = (
                    self.momentum * self.vel_output[k] - self.lr * grad
                )
                self.shadow_output[k] += self.vel_output[k]
                self.output_weight = list(self.output_weight)
                self.output_weight[k] = ternary_round(
                    self.shadow_output[k], threshold
                )
                self.output_weight = tuple(self.output_weight)
            
            # --- Backprop скрытых нейронов (STE) ---
            for j in range(self.n_hidden):
                g_to_hj = delta_out * self.output_weight[j + 1]
                sg = relu_grad(h_vals[j])
                dL_dhj = g_to_hj * sg
                
                new_w = list(self.hidden_weights[j])
                for k in range(len(self.shadow_hidden[j])):
                    grad = dL_dhj * biased_in[k]
                    self.vel_hidden[j][k] = (
                        self.momentum * self.vel_hidden[j][k] - self.lr * grad
                    )
                    self.shadow_hidden[j][k] += self.vel_hidden[j][k]
                    new_w[k] = ternary_round(
                        self.shadow_hidden[j][k], threshold
                    )
                self.hidden_weights[j] = tuple(new_w)
        
        return total_loss / len(dataset)
    
    def evaluate(self, dataset):
        correct = 0
        for sample, target in dataset:
            y_pred, _, _ = self.forward(sample)
            if y_pred == target:
                correct += 1
        return correct / len(dataset)
    
    def train(self, dataset, epochs=300, verbose=True):
        """Полный цикл обучения с annealing порога."""
        history = []
        best_acc = 0
        
        for epoch in range(epochs):
            # Annealing: порог плавно снижается от 1.0 до 0.3
            progress = epoch / max(epochs - 1, 1)
            threshold = 1.0 - 0.7 * progress
            
            avg_loss = self.train_epoch(dataset, threshold=threshold)
            acc = self.evaluate(dataset)
            if acc > best_acc:
                best_acc = acc
            history.append({
                "epoch": epoch, 
                "loss": avg_loss, 
                "accuracy": acc,
                "threshold": threshold
            })
            if verbose and (epoch % 50 == 0 or epoch == epochs - 1):
                print(f"Epoch {epoch:3d}: thr={threshold:.2f}, "
                      f"loss={avg_loss:.3f}, acc={acc:.2%}")
        return history, best_acc


def soft_sign(x, temperature=10.0):
    """Мягкая аппроксимация sign(): tanh(temperature * x)."""
    return math.tanh(temperature * x)


def soft_sign_grad(x, temperature=10.0):
    """Производная soft_sign."""
    t = temperature
    th = math.tanh(t * x)
    return t * (1 - th * th)


class QATTernaryTrainer(TernaryTrainer):
    """Quantization-Aware Training: continuous weights + soft activation."""
    
    def __init__(self, n_inputs, n_hidden, learning_rate=0.05, 
                 momentum=0.9, temperature=10.0, seed=42):
        super().__init__(n_inputs, n_hidden, learning_rate, momentum, seed)
        self.temperature = temperature
        
        # Непрерывные веса вместо дискретных
        random.seed(seed)
        self.cont_hidden = [
            [random.uniform(-1.0, 1.0) for _ in range(n_inputs + 1)]
            for _ in range(n_hidden)
        ]
        self.cont_output = [
            random.uniform(-1.0, 1.0) for _ in range(n_hidden + 1)
        ]
        
        # Velocity для momentum
        self.vel_cont_hidden = [[0.0] * (n_inputs + 1) for _ in range(n_hidden)]
        self.vel_cont_output = [0.0] * (n_hidden + 1)
    
    def forward_soft(self, inputs):
        """Прямой проход с мягкими активациями."""
        biased = (1,) + tuple(inputs)
        
        h_values = []
        h_pre = []  # pre-activation values для градиентов
        for w in self.cont_hidden:
            dot_val = sum(wi * xi for wi, xi in zip(w, biased))
            h_pre.append(dot_val)
            h_soft = soft_sign(dot_val, self.temperature)
            h_values.append(h_soft)
        
        out_biased = (1,) + tuple(h_values)
        dot_out = sum(wi * xi for wi, xi in zip(self.cont_output, out_biased))
        y_pred_soft = soft_sign(dot_out, self.temperature)
        
        return y_pred_soft, h_values, h_pre, biased
    
    def train_epoch_qat(self, dataset):
        """Эпоха QAT обучения."""
        total_loss = 0
        
        for sample, target in dataset:
            y_soft, h_soft_vals, h_pre_vals, biased_in = self.forward_soft(sample)
            
            loss = mse_loss(y_soft, target)
            total_loss += loss
            
            # --- Backprop через выходной слой ---
            delta_out = 2 * (y_soft - target) * soft_sign_grad(
                sum(wi * xi for wi, xi in zip(self.cont_output, (1,) + tuple(h_soft_vals))),
                self.temperature
            )
            
            out_biased = (1,) + tuple(h_soft_vals)
            for k in range(len(self.cont_output)):
                grad = delta_out * out_biased[k]
                self.vel_cont_output[k] = (
                    self.momentum * self.vel_cont_output[k] - self.lr * grad
                )
                self.cont_output[k] += self.vel_cont_output[k]
            
            # --- Backprop через скрытые нейроны ---
            for j in range(self.n_hidden):
                g_to_hj = delta_out * self.cont_output[j + 1]
                sg = soft_sign_grad(h_pre_vals[j], self.temperature)
                dL_dhj = g_to_hj * sg
                
                for k in range(len(self.cont_hidden[j])):
                    grad = dL_dhj * biased_in[k]
                    self.vel_cont_hidden[j][k] = (
                        self.momentum * self.vel_cont_hidden[j][k] - self.lr * grad
                    )
                    self.cont_hidden[j][k] += self.vel_cont_hidden[j][k]
        
        return total_loss / len(dataset)
    
    def evaluate_soft(self, dataset):
        """Оценка на мягких выходах (порог 0)."""
        correct = 0
        for sample, target in dataset:
            y_soft, _, _, _ = self.forward_soft(sample)
            pred = 1 if y_soft > 0 else (-1 if y_soft < 0 else 0)
            if pred == target:
                correct += 1
        return correct / len(dataset)
    
    def finalize_weights(self):
        """Квантование непрерывных весов в триты после обучения."""
        for j in range(self.n_hidden):
            self.hidden_weights[j] = tuple(ternary_round(w) for w in self.cont_hidden[j])
        self.output_weight = tuple(ternary_round(w) for w in self.cont_output)
    
    def train_qat(self, dataset, epochs=500, verbose=True):
        """Полный цикл QAT обучения."""
        history = []
        best_acc = 0
        
        for epoch in range(epochs):
            avg_loss = self.train_epoch_qat(dataset)
            acc = self.evaluate_soft(dataset)
            if acc > best_acc:
                best_acc = acc
            history.append({"epoch": epoch, "loss": avg_loss, "accuracy": acc})
            if verbose and (epoch % 100 == 0 or epoch == epochs - 1):
                print(f"Epoch {epoch:3d}: loss={avg_loss:.4f}, acc={acc:.2%}")
        
        # Финальное квантование
        self.finalize_weights()
        final_acc_hard = self.evaluate(dataset)
        print(f"\nAfter quantization: accuracy={final_acc_hard:.2%}")
        
        return history, best_acc, final_acc_hard



class STETrainerFixed:
    """Корректный STE: правильный порядок backprop + синхронный shadow-init + clip.
    Исправляет два бага TernaryTrainer (stage42). Сходится на XOR 8/8 сидов."""

    def __init__(self, n_inputs, n_hidden, lr=0.1, momentum=0.9, seed=42):
        import random
        rng = random.Random(seed)
        trits = (-1, 0, 1)
        self.n_inputs = n_inputs
        self.n_hidden = n_hidden
        self.lr = lr
        self.momentum = momentum
        self.SH = [[float(rng.choice(trits)) for _ in range(n_inputs + 1)] for _ in range(n_hidden)]
        self.SO = [float(rng.choice(trits)) for _ in range(n_hidden + 1)]
        self.VH = [[0.0] * (n_inputs + 1) for _ in range(n_hidden)]
        self.VO = [0.0] * (n_hidden + 1)

    @staticmethod
    def _tround(v):
        return 1 if v > 0.5 else (-1 if v < -0.5 else 0)

    def _discrete(self):
        hw = [tuple(self._tround(w) for w in r) for r in self.SH]
        ow = tuple(self._tround(w) for w in self.SO)
        return hw, ow

    def forward(self, inputs):
        hw, ow = self._discrete()
        b = (1,) + tuple(inputs)
        hp = [sum(w * x for w, x in zip(r, b)) for r in hw]
        hv = [1 if d > 0 else (-1 if d < 0 else 0) for d in hp]
        op = sum(w * x for w, x in zip(ow, (1,) + tuple(hv)))
        y = 1 if op > 0 else (-1 if op < 0 else 0)
        return y, hv, b, ow

    def train_epoch(self, dataset):
        total = 0.0
        for s, t in dataset:
            y, hv, b, ow = self.forward(s)
            total += (y - t) ** 2
            d_out = 2 * (y - t)
            g_out = [d_out * x for x in (1,) + tuple(hv)]
            g_hid = [[d_out * ow[j + 1] * x for x in b] for j in range(self.n_hidden)]
            for k in range(len(self.SO)):
                self.VO[k] = self.momentum * self.VO[k] - self.lr * g_out[k]
                self.SO[k] = max(-1.0, min(1.0, self.SO[k] + self.VO[k]))
            for j in range(self.n_hidden):
                for k in range(len(b)):
                    self.VH[j][k] = self.momentum * self.VH[j][k] - self.lr * g_hid[j][k]
                    self.SH[j][k] = max(-1.0, min(1.0, self.SH[j][k] + self.VH[j][k]))
        return total / len(dataset)

    def evaluate(self, dataset):
        c = 0
        for s, t in dataset:
            y, _, _, _ = self.forward(s)
            if y == t:
                c += 1
        return c / len(dataset)

    def train(self, dataset, epochs=400, verbose=True):
        best = 0.0
        hist = []
        for e in range(epochs):
            loss = self.train_epoch(dataset)
            acc = self.evaluate(dataset)
            best = max(best, acc)
            hist.append({"epoch": e, "loss": loss, "accuracy": acc})
            if verbose and (e % 50 == 0 or e == epochs - 1):
                print(f"Epoch {e:3d}: loss={loss:.3f}, acc={acc:.2%}")
            if best == 1.0:
                break
        return hist, best

    def weights(self):
        return self._discrete()
