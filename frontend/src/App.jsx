import React, { useRef, useState } from "react";

const GENERIC_ERROR = "Не удалось выполнить расчёт. Попробуйте снова.";

// trace-unit: code:ui.normalizeOperand | implements: FR-CALC-001 DR-001
export function normalizeOperand(raw) {
  return raw.trim().replaceAll(",", ".");
}

// trace-unit: code:ui.calculateRequest | implements: AR-CALC-001 FR-CALC-001 FR-CALC-004 NFR-002 NFR-003
async function calculateRequest(left, right, operation) {
  const response = await fetch("/api/v1/calculate", {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({
      operation, left: normalizeOperand(left), right: normalizeOperand(right)
    }),
  });
  if (response.ok) {
    const json = await response.json();
    if (typeof json.result !== "string") throw new Error(GENERIC_ERROR);
    return { result: json.result };
  }
  if (response.status === 422) {
    const json = await response.json();
    if (json?.error?.code === "validation_error") {
      const messages = Object.entries(json.error.fields ?? {}).map(([field, text]) => {
        const name = { left: "Первое число", right: "Второе число", operation: "Операция", request: "Запрос" }[field];
        return name && typeof text === "string" ? name + ": " + text : "";
      }).filter(Boolean);
      return { error: messages.join(" ") || "Проверьте введённые данные." };
    }
  }
  throw new Error(GENERIC_ERROR);
}

// trace-unit: code:ui.App | implements: UI-CALC-001 FR-CALC-001 FR-CALC-003 FR-CALC-005 NFR-001 CON-002
export function App() {
  const [left, setLeft] = useState("");
  const [right, setRight] = useState("");
  const [operation, setOperation] = useState("add");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const running = useRef(false);

  // trace-unit: code:ui.App.change | implements: FR-CALC-003 FR-CALC-005
  function change(setter, value) {
    setter(value);
    setResult(null);
    setError("");
  }

  // trace-unit: code:ui.App.submit | implements: FR-CALC-003 FR-CALC-004 FR-CALC-005 NFR-002
  async function submit(event) {
    event.preventDefault();
    if (running.current) return;
    running.current = true;
    setPending(true);
    setResult(null);
    setError("");
    try {
      const answer = await calculateRequest(left, right, operation);
      if ("result" in answer) setResult(answer.result);
      else setError(answer.error);
    } catch {
      setError(GENERIC_ERROR);
    } finally {
      running.current = false;
      setPending(false);
    }
  }

  return (
    <main className="page">
      <section className="calculator" aria-labelledby="heading">
        <header>
          <h1 id="heading">Калькулятор</h1>
          <p className="intro">Сложение и вычитание десятичных чисел.</p>
        </header>
        <form onSubmit={submit} noValidate>
          <fieldset disabled={pending} className="controls">
            <label htmlFor="left">Первое число</label>
            <input id="left" data-testid="operand-left" value={left}
              onChange={e => change(setLeft, e.target.value)}
              type="text" inputMode="decimal" autoComplete="off" placeholder="Например, 12,5" />

            <fieldset className="operations">
              <legend>Операция</legend>
              <div className="operation-options">
                <label className={operation === "add" ? "option selected" : "option"}>
                  <input type="radio" name="operation" value="add" data-testid="operation-add"
                    checked={operation === "add"} onChange={() => change(setOperation, "add")} />
                  Сложение (+)
                </label>
                <label className={operation === "subtract" ? "option selected" : "option"}>
                  <input type="radio" name="operation" value="subtract" data-testid="operation-subtract"
                    checked={operation === "subtract"} onChange={() => change(setOperation, "subtract")} />
                  Вычитание (−)
                </label>
              </div>
            </fieldset>
            <label htmlFor="right">Второе число</label>
            <input id="right" data-testid="operand-right" value={right}
              onChange={e => change(setRight, e.target.value)}
              type="text" inputMode="decimal" autoComplete="off" placeholder="Например, 3" />
            <p className="hint">До 12 целых и 6 дробных цифр; точка или запятая.</p>
            <button type="submit" data-testid="calculate">{pending ? "Вычисляем…" : "Вычислить"}</button>
          </fieldset>
        </form>

        <div className="result-region" aria-live="polite" aria-atomic="true">
          {result !== null && <div className="result">
            <span>Результат</span><output data-testid="result">{result}</output>
          </div>}
        </div>
        {error && <div className="error" data-testid="error" role="alert">{error}</div>}
      </section>
    </main>
  );
}
