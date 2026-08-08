# Streamlit 项目首页导航 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将静态首页改造成可跳转到各个本地 Streamlit 服务的项目导航页，并登记当前 AKI 项目。

**Architecture:** `index.html` 中的 `projects` 数组继续作为唯一配置源。渲染逻辑根据 `kind: "local-service"` 显示本地服务标识，并把卡片链接到对应的 localhost 端口；静态检查读取该 HTML，保护 AKI 项目及端口约定不被误改。

**Tech Stack:** HTML、CSS、原生 JavaScript、Python 标准库 `unittest`。

## Global Constraints

- 每个 Streamlit 项目使用独立端口，按 `8501`、`8502`、`8503` 连续分配。
- AKI 项目地址必须为 `http://localhost:8501`。
- 首页只负责跳转，不启动、探测或代理 Streamlit 服务。
- 不增加第三方测试依赖。

---

## File Structure

- Modify: `index.html` — 项目配置、卡片类型文案与启动说明。
- Create: `tests/test_index.py` — 验证首页登记了正确的本地 AKI 服务。

### Task 1: 为首页服务登记建立静态验证

**Files:**
- Create: `tests/test_index.py`
- Test: `tests/test_index.py`

**Interfaces:**
- Consumes: 项目根目录中的 UTF-8 `index.html`。
- Produces: `IndexProjectRegistrationTests.test_aki_project_uses_the_first_streamlit_port()`，可由 `python -m unittest tests.test_index` 调用。

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path
import unittest


class IndexProjectRegistrationTests(unittest.TestCase):
    def test_aki_project_uses_the_first_streamlit_port(self) -> None:
        index_html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")

        self.assertIn('title: "术后 AKI 风险预测"', index_html)
        self.assertIn('href: "http://localhost:8501"', index_html)
        self.assertIn('kind: "local-service"', index_html)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_index`

Expected: FAIL because `index.html` still contains sample project records and has no `local-service` AKI record at port `8501`.

- [ ] **Step 3: Keep the test as the regression check**

Do not alter the test after the expected failure. The exact three assertions specify the required public configuration: project title, localhost destination, and local-service type.

- [ ] **Step 4: Commit**

This workspace is not a Git repository. Do not run a commit; continue with Task 2 and report the limitation in the handoff.

### Task 2: 登记 AKI 本地服务并调整首页文案

**Files:**
- Modify: `index.html` — `projects` array, icon map, destination label, and helper text.
- Test: `tests/test_index.py`

**Interfaces:**
- Consumes: a project object with `title`, `description`, `href`, `kind`, and optional `featured` fields.
- Produces: an anchor card to `http://localhost:8501` for the AKI project; later cards can use `kind: "local-service"` with incrementing localhost ports.

- [ ] **Step 1: Write minimal implementation**

Replace the sample `projects` records with this AKI record:

```javascript
const projects = [
  {
    title: "术后 AKI 风险预测",
    description: "围术期急性肾损伤风险预测与结果展示",
    href: "http://localhost:8501",
    kind: "local-service",
    featured: true
  }
];
```

Extend `icons` with a `local-service` icon and render the destination label with:

```javascript
const destination = project.kind === "remote"
  ? "在线入口"
  : project.kind === "local-service"
    ? "本地服务 · 8501"
    : "本地文件夹";
```

Change the helper copy to state that a project must be started before its card is opened, and include the AKI command:

```html
<code>cd AKI_Web; python -m streamlit run app.py --server.port 8501</code>
```

Keep external-link behavior only for `kind === "remote"`; local-service links must open in the same tab.

- [ ] **Step 2: Run the focused test to verify it passes**

Run: `python -m unittest tests.test_index`

Expected: PASS with one test.

- [ ] **Step 3: Run a syntax-level HTML check**

Run: `python -c "from pathlib import Path; html = Path('index.html').read_text(encoding='utf-8'); assert '<script>' in html and '</script>' in html; assert 'http://localhost:8501' in html; print('index.html structure check passed')"`

Expected: `index.html structure check passed`.

- [ ] **Step 4: Manual browser verification**

Open `index.html` locally. Confirm that the single featured card is visible as “术后 AKI 风险预测”, its label reads “本地服务 · 8501”, and clicking it navigates to `http://localhost:8501`. If the service is not running, the expected result is a browser connection failure.

- [ ] **Step 5: Commit**

This workspace is not a Git repository. Do not run a commit; report the changed files and test commands instead.
