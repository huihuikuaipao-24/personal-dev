from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import models, schemas

# 启动前创建表：确保 SQLite 里有我们需要的表结构
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Podcast Journal", version="0.1.0")


@app.get("/", response_class=HTMLResponse)
def landing_page():
    """
    一个简单的卡通风格页面，用前端 JS 调用 /records 接口展示数据。
    """
    return """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8" />
        <title>我的播客小本本</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style>
            :root {
                --bg: #fdf6ff;
                --card-bg: #ffffff;
                --accent: #ff9aa2;
                --accent-2: #ffdac1;
                --accent-3: #e2f0cb;
                --text-main: #333333;
                --text-sub: #666666;
                --border-soft: #ffd1dc;
                --shadow-soft: 0 10px 25px rgba(0, 0, 0, 0.06);
            }

            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                padding: 0;
                font-family: system-ui, -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", sans-serif;
                background: radial-gradient(circle at top left, #ffe9f3 0, #fdf6ff 45%, #f3f4ff 100%);
                color: var(--text-main);
            }

            .page {
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                align-items: center;
                padding: 32px 16px 48px;
            }

            .app-card {
                width: 100%;
                max-width: 960px;
                background: var(--card-bg);
                border-radius: 24px;
                box-shadow: var(--shadow-soft);
                padding: 24px 20px 28px;
                border: 2px solid var(--border-soft);
                position: relative;
                overflow: hidden;
            }

            .app-card::before {
                content: "";
                position: absolute;
                width: 160px;
                height: 160px;
                border-radius: 50%;
                background: rgba(255, 218, 193, 0.4);
                top: -60px;
                right: -40px;
                z-index: 0;
            }

            .app-card::after {
                content: "";
                position: absolute;
                width: 120px;
                height: 120px;
                border-radius: 50%;
                background: rgba(226, 240, 203, 0.6);
                bottom: -40px;
                left: -40px;
                z-index: 0;
            }

            .app-inner {
                position: relative;
                z-index: 1;
            }

            .header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 12px;
                margin-bottom: 18px;
            }

            .title-block {
                display: flex;
                align-items: center;
                gap: 12px;
            }

            .logo-badge {
                width: 44px;
                height: 44px;
                border-radius: 18px;
                background: linear-gradient(135deg, #ff9aa2, #ffb7b2);
                display: flex;
                align-items: center;
                justify-content: center;
                box-shadow: 0 8px 16px rgba(255, 154, 162, 0.45);
                transform: rotate(-6deg);
            }

            .logo-icon {
                font-size: 26px;
            }

            .title-text {
                display: flex;
                flex-direction: column;
            }

            .title-main {
                font-size: 22px;
                font-weight: 800;
                letter-spacing: 0.03em;
            }

            .title-sub {
                font-size: 13px;
                color: var(--text-sub);
            }

            .pill {
                padding: 6px 12px;
                border-radius: 999px;
                font-size: 11px;
                display: inline-flex;
                align-items: center;
                gap: 6px;
                background: rgba(255, 255, 255, 0.7);
                border: 1px dashed rgba(255, 154, 162, 0.7);
                color: var(--text-sub);
            }

            .pill-dot {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                background: #ff9aa2;
                box-shadow: 0 0 0 4px rgba(255, 154, 162, 0.35);
            }

            .layout {
                display: grid;
                grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
                gap: 16px;
            }

            @media (max-width: 768px) {
                .layout {
                    grid-template-columns: minmax(0, 1fr);
                }

                .header {
                    flex-direction: column;
                    align-items: flex-start;
                }
            }

            .section-title {
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 8px;
                display: flex;
                align-items: center;
                gap: 8px;
            }

            .section-title span {
                font-size: 16px;
            }

            .section-title .label {
                font-size: 12px;
                padding: 2px 8px;
                border-radius: 999px;
                background: rgba(255, 218, 193, 0.6);
            }

            .form-card,
            .list-card {
                background: rgba(255, 255, 255, 0.9);
                border-radius: 18px;
                padding: 14px 14px 16px;
                border: 1px solid rgba(255, 209, 220, 0.8);
                box-shadow: 0 6px 14px rgba(0, 0, 0, 0.03);
            }

            .form-grid {
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 10px;
                margin-bottom: 10px;
            }

            .form-row-full {
                margin-bottom: 10px;
            }

            .field-label {
                font-size: 11px;
                font-weight: 600;
                margin-bottom: 4px;
                color: var(--text-sub);
            }

            input[type="text"],
            input[type="number"],
            input[type="date"],
            textarea {
                width: 100%;
                border-radius: 12px;
                border: 1px solid rgba(0, 0, 0, 0.06);
                padding: 8px 10px;
                font-size: 13px;
                outline: none;
                transition: border-color 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease;
                background-color: rgba(255, 255, 255, 0.9);
            }

            input:focus,
            textarea:focus {
                border-color: rgba(255, 154, 162, 0.9);
                box-shadow: 0 0 0 2px rgba(255, 154, 162, 0.3);
                background-color: #ffffff;
            }

            textarea {
                resize: vertical;
                min-height: 80px;
                max-height: 220px;
            }

            .button-row {
                display: flex;
                justify-content: flex-end;
                gap: 8px;
                margin-top: 4px;
            }

            .btn {
                border-radius: 999px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                border: none;
                cursor: pointer;
                display: inline-flex;
                align-items: center;
                gap: 6px;
                transition: transform 0.1s ease, box-shadow 0.1s ease, background-color 0.15s ease;
            }

            .btn-primary {
                background: linear-gradient(135deg, #ff9aa2, #ffb7b2);
                color: #ffffff;
                box-shadow: 0 6px 14px rgba(255, 154, 162, 0.55);
            }

            .btn-secondary {
                background: rgba(255, 255, 255, 0.9);
                color: var(--text-main);
                border: 1px solid rgba(0, 0, 0, 0.06);
            }

            .btn:active {
                transform: translateY(1px) scale(0.99);
                box-shadow: 0 3px 8px rgba(0, 0, 0, 0.12);
            }

            .btn-emoji {
                font-size: 16px;
            }

            .hint-row {
                margin-top: 4px;
                font-size: 11px;
                color: var(--text-sub);
                display: flex;
                align-items: center;
                gap: 6px;
            }

            .hint-tag {
                padding: 2px 8px;
                border-radius: 999px;
                background: rgba(226, 240, 203, 0.85);
                font-size: 10px;
            }

            .records-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 6px;
            }

            .records-count {
                font-size: 11px;
                color: var(--text-sub);
            }

            .records-toggle {
                font-size: 11px;
                cursor: pointer;
                color: #6c5ce7;
                display: inline-flex;
                align-items: center;
                gap: 4px;
            }

            .record-list {
                display: flex;
                flex-direction: column;
                gap: 8px;
                max-height: 360px;
                overflow: auto;
                padding-right: 4px;
            }

            .record-card {
                background: #ffffff;
                border-radius: 14px;
                padding: 10px 11px;
                border: 1px solid rgba(0, 0, 0, 0.04);
                display: grid;
                grid-template-columns: 32px minmax(0, 1fr);
                gap: 8px;
            }

            .record-avatar {
                width: 32px;
                height: 32px;
                border-radius: 12px;
                background: linear-gradient(135deg, #ffdac1, #e2f0cb);
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
            }

            .record-main {
                display: flex;
                flex-direction: column;
                gap: 4px;
            }

            .record-title-row {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
            }

            .record-episode {
                font-size: 13px;
                font-weight: 600;
            }

            .record-meta {
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                gap: 4px;
                font-size: 11px;
                color: var(--text-sub);
            }

            .badge {
                padding: 2px 7px;
                border-radius: 999px;
                background: rgba(255, 218, 193, 0.85);
            }

            .badge-outline {
                padding: 1px 6px;
                border-radius: 999px;
                border: 1px dashed rgba(0, 0, 0, 0.16);
                background: rgba(255, 255, 255, 0.7);
            }

            .record-notes {
                font-size: 12px;
                color: var(--text-main);
                white-space: pre-wrap;
            }

            .empty-state {
                padding: 18px 12px;
                text-align: center;
                font-size: 13px;
                color: var(--text-sub);
            }

            .empty-large-emoji {
                font-size: 28px;
                margin-bottom: 6px;
            }

            .status-bar {
                margin-top: 8px;
                font-size: 11px;
                color: var(--text-sub);
                display: flex;
                justify-content: space-between;
                gap: 8px;
                align-items: center;
            }

            .status-dot {
                width: 8px;
                height: 8px;
                border-radius: 50%;
                background: #2ecc71;
                box-shadow: 0 0 0 4px rgba(46, 204, 113, 0.25);
                margin-right: 4px;
            }

            .status-error {
                color: #e74c3c;
            }

            .status-error-dot {
                background: #e74c3c;
                box-shadow: 0 0 0 4px rgba(231, 76, 60, 0.25);
            }

            a {
                color: #0984e3;
                text-decoration: none;
            }

            a:hover {
                text-decoration: underline;
            }
        </style>
    </head>
    <body>
        <div class="page">
            <div class="app-card">
                <div class="app-inner">
                    <div class="header">
                        <div class="title-block">
                            <div class="logo-badge">
                                <div class="logo-icon">🎧</div>
                            </div>
                            <div class="title-text">
                                <div class="title-main">我的播客小本本</div>
                                <div class="title-sub">轻量级 · 自用 · 只记录你在乎的那些集</div>
                            </div>
                        </div>
                        <div class="pill">
                            <div class="pill-dot"></div>
                            <span>后端: FastAPI · 数据库: SQLite</span>
                        </div>
                    </div>

                    <div class="layout">
                        <div class="form-card">
                            <div class="section-title">
                                <span>📝</span>
                                <span>记一条新播客</span>
                                <span class="label">Create</span>
                            </div>
                            <div class="form-grid">
                                <div>
                                    <div class="field-label">播客节目名称 *</div>
                                    <input id="podcast_title" type="text" placeholder="例如：得意忘形 / 随机波动" />
                                </div>
                                <div>
                                    <div class="field-label">单集标题 *</div>
                                    <input id="episode_title" type="text" placeholder="这一集大概讲了什么？" />
                                </div>
                                <div>
                                    <div class="field-label">集数（可选）</div>
                                    <input id="episode_number" type="number" min="0" placeholder="例如：42" />
                                </div>
                                <div>
                                    <div class="field-label">链接（可选）</div>
                                    <input id="url" type="text" placeholder="播客链接，方便回听" />
                                </div>
                            </div>

                            <div class="form-row-full">
                                <div class="field-label">听完的日期（可选）</div>
                                <input id="listened_date" type="date" />
                            </div>

                            <div class="form-row-full">
                                <div class="field-label">笔记 / 想法（可选）</div>
                                <textarea id="notes" placeholder="随便写点收获、金句、情绪…"></textarea>
                            </div>

                            <div class="button-row">
                                <button class="btn btn-secondary" type="button" id="btn-clear">
                                    <span class="btn-emoji">🧽</span>
                                    清空
                                </button>
                                <button class="btn btn-primary" type="button" id="btn-save">
                                    <span class="btn-emoji">✨</span>
                                    记一条
                                </button>
                            </div>

                            <div class="hint-row">
                                <span class="hint-tag">小提示</span>
                                <span>只要填「节目名称」和「单集标题」就可以，其它都可以先空着。</span>
                            </div>
                        </div>

                        <div class="list-card">
                            <div class="section-title">
                                <span>📚</span>
                                <span>最近的记录</span>
                                <span class="label">History</span>
                            </div>

                            <div class="records-header">
                                <div class="records-count" id="records-count">还没有记录</div>
                                <div style="display: flex; gap: 6px; align-items: center;">
                                    <input
                                        id="search_input"
                                        type="text"
                                        placeholder="搜索节目名 / 单集标题 / 笔记关键字"
                                        style="
                                            font-size: 11px;
                                            padding: 6px 8px;
                                            border-radius: 999px;
                                            border: 1px solid rgba(0,0,0,0.08);
                                            width: 170px;
                                            background: rgba(255,255,255,0.9);
                                        "
                                    />
                                    <div class="records-toggle" id="records-refresh">
                                        <span>刷新</span>
                                        <span>🔄</span>
                                    </div>
                                </div>
                            </div>

                            <div id="record-list" class="record-list">
                                <div class="empty-state">
                                    <div class="empty-large-emoji">☕</div>
                                    <div>这里暂时空空的。记一条你刚刚听完、还在脑子里回响的那集吧。</div>
                                </div>
                            </div>

                            <div class="status-bar" id="status-bar">
                                <div>
                                    <span class="status-dot"></span>
                                    <span id="status-text">后端连接正常。</span>
                                </div>
                                <div>
                                    <a href="/docs" target="_blank" rel="noreferrer">API 文档 / 调试 &rarr;</a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            const apiBase = "";

            function $(id) {
                return document.getElementById(id);
            }

            function setStatus(message, isError = false) {
                const bar = $("status-bar");
                const text = $("status-text");
                const dot = bar.querySelector(".status-dot");
                text.textContent = message;
                if (isError) {
                    bar.classList.add("status-error");
                    dot.classList.add("status-error-dot");
                } else {
                    bar.classList.remove("status-error");
                    dot.classList.remove("status-error-dot");
                }
            }

            function getFormData() {
                const data = {
                    podcast_title: $("podcast_title").value.trim(),
                    episode_title: $("episode_title").value.trim(),
                    episode_number: $("episode_number").value ? Number($("episode_number").value) : null,
                    url: $("url").value.trim() || null,
                    listened_date: $("listened_date").value || null,
                    notes: $("notes").value.trim() || null,
                };
                return data;
            }

            function clearForm() {
                ["podcast_title", "episode_title", "episode_number", "url", "listened_date", "notes"].forEach((id) => {
                    const el = $(id);
                    if (!el) return;
                    if (el.tagName === "INPUT" || el.tagName === "TEXTAREA") {
                        el.value = "";
                    }
                });
            }

            function formatDate(dateStr) {
                if (!dateStr) return "日期未知";
                try {
                    const d = new Date(dateStr);
                    if (Number.isNaN(d.getTime())) return dateStr;
                    const y = d.getFullYear();
                    const m = String(d.getMonth() + 1).padStart(2, "0");
                    const day = String(d.getDate()).padStart(2, "0");
                    return y + "-" + m + "-" + day;
                } catch {
                    return dateStr;
                }
            }

            function pickEmoji(title) {
                if (!title) return "🎧";
                const lowers = title.toLowerCase();
                if (lowers.includes("心") || lowers.includes("情") || lowers.includes("emo")) return "💗";
                if (lowers.includes("科") || lowers.includes("tech") || lowers.includes("科技")) return "🧪";
                if (lowers.includes("商") || lowers.includes("钱") || lowers.includes("finance")) return "💰";
                if (lowers.includes("随") || lowers.includes("闲") || lowers.includes("漫")) return "🍵";
                return "🎧";
            }

            let allRecords = [];

            function renderRecords(records) {
                const listEl = $("record-list");
                const countEl = $("records-count");

                if (!records || records.length === 0) {
                    listEl.innerHTML = \`
                        <div class="empty-state">
                            <div class="empty-large-emoji">☕</div>
                            <div>这里暂时空空的。记一条你刚刚听完、还在脑子里回响的那集吧。</div>
                        </div>
                    \`;
                    countEl.textContent = "还没有记录";
                    return;
                }

                countEl.textContent = "共 " + records.length + " 条记录";

                listEl.innerHTML = records
                    .map((r) => {
                        const emoji = pickEmoji(r.podcast_title || "");
                        const listened = formatDate(r.listened_date);
                        const created = r.created_at
                            ? new Date(r.created_at).toLocaleString("zh-CN", {
                                  hour12: false,
                                  year: "numeric",
                                  month: "2-digit",
                                  day: "2-digit",
                                  hour: "2-digit",
                                  minute: "2-digit",
                              })
                            : "";
                        const epNo = r.episode_number != null ? \`#\${r.episode_number}\` : "";

                        const safeNotes =
                            r.notes && r.notes.length > 0
                                ? r.notes.length > 160
                                    ? r.notes.slice(0, 160) + "…"
                                    : r.notes
                                : "";

                        return \`
                            <div class="record-card">
                                <div class="record-avatar">\${emoji}</div>
                                <div class="record-main">
                                    <div class="record-title-row">
                                        <div class="record-episode">\${r.podcast_title || "未命名节目"} · \${r.episode_title || "未命名单集"}</div>
                                    </div>
                                    <div class="record-meta">
                                        \${epNo ? \`<span class="badge">第 \${epNo.slice(1)} 集</span>\` : ""}
                                        <span class="badge-outline">听完：\${listened}</span>
                                        \${created ? \`<span class="badge-outline">记录于：\${created}</span>\` : ""}
                                        \${r.url ? \`<a href="\${r.url}" target="_blank" rel="noreferrer">跳转本集</a>\` : ""}
                                    </div>
                                    \${safeNotes ? \`<div class="record-notes">\${safeNotes}</div>\` : ""}
                                </div>
                            </div>
                        \`;
                    })
                    .join("");
            }

            function applySearchFilter() {
                const q = ($("search_input").value || "").trim().toLowerCase();
                if (!q) {
                    renderRecords(allRecords);
                    return;
                }
                const filtered = allRecords.filter((r) => {
                    const fields = [
                        r.podcast_title || "",
                        r.episode_title || "",
                        r.notes || "",
                    ]
                        .join(" ")
                        .toLowerCase();
                    return fields.includes(q);
                });
                renderRecords(filtered);
            }

            async function fetchRecords() {
                try {
                    setStatus("正在加载记录…");
                    const res = await fetch(apiBase + "/records");
                    if (!res.ok) throw new Error("HTTP " + res.status);
                    const data = await res.json();
                    allRecords = Array.isArray(data) ? data : [];
                    applySearchFilter();
                    setStatus("后端连接正常。");
                } catch (err) {
                    console.error(err);
                    setStatus("加载记录失败，请检查后端是否在运行。", true);
                }
            }

            async function saveRecord() {
                const data = getFormData();
                if (!data.podcast_title || !data.episode_title) {
                    setStatus("请至少填写「节目名称」和「单集标题」。", true);
                    return;
                }
                try {
                    setStatus("正在保存…");
                    const res = await fetch(apiBase + "/records", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(data),
                    });
                    if (!res.ok) throw new Error("HTTP " + res.status);
                    await res.json();
                    clearForm();
                    setStatus("已保存一条新记录 ✨");
                    fetchRecords();
                } catch (err) {
                    console.error(err);
                    setStatus("保存失败，请检查后端是否在运行。", true);
                }
            }

            window.addEventListener("DOMContentLoaded", () => {
                $("btn-save").addEventListener("click", saveRecord);
                $("btn-clear").addEventListener("click", clearForm);
                $("records-refresh").addEventListener("click", fetchRecords);
                $("search_input").addEventListener("input", applySearchFilter);
                fetchRecords();
            });
        </script>
    </body>
    </html>
    """


@app.post("/records", response_model=schemas.PodcastRecordRead)
def create_record(
    record_in: schemas.PodcastRecordCreate,
    db: Session = Depends(get_db),
):
    """
    新增一条播客记录。
    """
    db_obj = models.PodcastRecord(**record_in.model_dump())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


@app.get("/records", response_model=list[schemas.PodcastRecordRead])
def list_records(db: Session = Depends(get_db)):
    """
    查看所有播客记录，按创建时间倒序排列（最新的在前）。
    """
    records = (
        db.query(models.PodcastRecord)
        .order_by(models.PodcastRecord.created_at.desc())
        .all()
    )
    return records

