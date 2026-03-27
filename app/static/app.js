async function postJson(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

function toPayload(form) {
  const raw = Object.fromEntries(new FormData(form).entries());
  if (raw.quantity !== undefined) raw.quantity = Number(raw.quantity);
  if (raw.stock_now !== undefined) raw.stock_now = Number(raw.stock_now);
  return raw;
}

document.getElementById("sale-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await postJson("/api/sales", toPayload(e.target));
    alert("销售数据已保存");
    e.target.reset();
  } catch (err) {
    alert("提交失败: " + err.message);
  }
});

document.getElementById("stock-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await postJson("/api/stock", toPayload(e.target));
    alert("库存数据已保存");
    e.target.reset();
  } catch (err) {
    alert("保存失败: " + err.message);
  }
});

document.getElementById("train-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = new FormData(e.target);
  const res = await fetch("/api/train", { method: "POST", body: data });
  const node = document.getElementById("train-result");
  if (!res.ok) {
    node.textContent = "训练失败";
    return;
  }
  node.textContent = JSON.stringify(await res.json(), null, 2);
});

document.getElementById("forecast-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = new FormData(e.target);
  const res = await fetch("/api/forecast", { method: "POST", body: data });
  const node = document.getElementById("forecast-result");
  if (!res.ok) {
    node.textContent = "预测失败";
    return;
  }
  node.textContent = JSON.stringify(await res.json(), null, 2);
  await loadForecasts();
});

document.getElementById("refresh-btn").addEventListener("click", loadForecasts);

async function loadForecasts() {
  const box = document.getElementById("forecast-list");
  const res = await fetch("/api/forecasts?limit=20");
  if (!res.ok) {
    box.textContent = "加载失败";
    return;
  }
  const rows = await res.json();
  if (rows.length === 0) {
    box.textContent = "暂无记录";
    return;
  }
  box.innerHTML = rows
    .map(
      (r) =>
        `<div class="row"><b>${r.fruit_name}</b> | 周起始 ${r.week_start} | 预测 ${r.predicted_total} | 安全库存 ${r.safety_stock} | 建议备货 ${r.recommended_stock}</div>`
    )
    .join("");
}

loadForecasts();
