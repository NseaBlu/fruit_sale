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

async function loadStatus() {
  const node = document.getElementById("app-status");
  if (!node) return;
  try {
    const res = await fetch("/api/status");
    if (!res.ok) throw new Error(await res.text());
    const st = await res.json();
    if (st.tables_ok && st.db_exists) {
      node.classList.add("status-ok");
      node.classList.remove("status-bad");
      const missing = st.missing_tables && st.missing_tables.length ? st.missing_tables.join(", ") : "";
      node.textContent = `后端正常：DB已存在（${st.db_path}）${missing ? "缺失表：" + missing : ""}`;
    } else {
      node.classList.add("status-bad");
      node.classList.remove("status-ok");
      const missing = st.missing_tables && st.missing_tables.length ? st.missing_tables.join(", ") : "（无）";
      node.textContent = `后端/数据库异常：db_exists=${st.db_exists}，缺失表：${missing}`;
    }
  } catch (e) {
    node.classList.add("status-bad");
    node.classList.remove("status-ok");
    node.textContent = "状态检查失败：请先确认后端已启动";
  }
}

loadStatus();

function buildQuery(params) {
  const items = [];
  for (const [k, v] of Object.entries(params)) {
    if (v === undefined || v === null) continue;
    const s = String(v).trim();
    if (s === "") continue;
    items.push(encodeURIComponent(k) + "=" + encodeURIComponent(s));
  }
  return items.length ? "?" + items.join("&") : "";
}

function renderRows(box, rows, renderFn, emptyText) {
  if (!rows || rows.length === 0) {
    box.textContent = emptyText || "暂无记录";
    return;
  }
  box.innerHTML = rows.map(renderFn).join("");
}

async function loadSalesList({ fruitName, limit }) {
  const box = document.getElementById("sales-list");
  const query = buildQuery({ fruit_name: fruitName, limit: limit });
  const res = await fetch("/api/sales" + query);
  if (!res.ok) {
    box.textContent = "加载失败";
    return;
  }
  const rows = await res.json();
  renderRows(
    box,
    rows,
    (r) =>
      `<div class="row">
        <b>${r.fruit_name}</b> | 量 ${r.quantity} | 时间 ${r.sale_time}
      </div>`,
    "暂无销售记录"
  );
}

async function loadStockList({ fruitName, limit }) {
  const box = document.getElementById("stock-list");
  const query = buildQuery({ fruit_name: fruitName, limit: limit });
  const res = await fetch("/api/stock" + query);
  if (!res.ok) {
    box.textContent = "加载失败";
    return;
  }
  const rows = await res.json();
  renderRows(
    box,
    rows,
    (r) =>
      `<div class="row">
        <b>${r.fruit_name}</b> | 库存 ${r.stock_now} | 时间 ${r.record_time}
      </div>`,
    "暂无库存快照"
  );
}

document.getElementById("sales-view-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = new FormData(e.target);
  const fruitName = data.get("fruit_name") || "";
  const limit = Number(data.get("limit") || 20);
  await loadSalesList({ fruitName, limit });
});

document.getElementById("stock-view-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = new FormData(e.target);
  const fruitName = data.get("fruit_name") || "";
  const limit = Number(data.get("limit") || 20);
  await loadStockList({ fruitName, limit });
});
