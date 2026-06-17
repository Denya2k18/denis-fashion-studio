# Plan: Admin Panel & Portfolio Improvements

## Overview
4 features for the admin panel (admin.html) and portfolio page (index.html).

---

## Feature 1: Color Picker with Presets

**Goal:** Replace the heroGradient textarea with a visual color picker + preset buttons.

**Files changed:** `admin.html`

**Implementation:**
- Replace `<textarea id="f-heroGradient">` with:
  - Row of preset gradient buttons (8-10 popular combos)
  - Two `<input type="color">` for start/end color of gradient
  - Direction selector (horizontal/vertical/diagonal)
  - Preview box showing live gradient
  - Hidden input storing the final CSS value
- Presets: common brand colors, dark themes, warm/cool pairs
- `collectFormData()` reads from hidden input (same field name: `heroGradient`)

**Backward compatible:** Yes — stores same CSS gradient string format.

---

## Feature 2: Multi-File Upload in Gallery

**Goal:** Select multiple images at once, auto-create gallery items for each.

**Files changed:** `admin.html`

**Implementation:**
- Add "Загрузить несколько" button next to "Добавить изображение"
- Click → opens `<input type="file" multiple accept="image/*">`
- For each selected file:
  1. Show upload progress
  2. Upload to server via `POST /api/upload`
  3. Auto-create gallery item with preview + empty label field
- Keep existing single-item "Добавить изображение" button

**Backward compatible:** Yes — gallery format unchanged `[{ url, label }]`

---

## Feature 3: Inline Images in Text Blocks

**Goal:** Insert images between paragraphs in About, Competitors, and Result sections.

**Files changed:** `admin.html`, `index.html`, `admin_server.py` (data model)

**Implementation:**
- Replace each textarea (about, competitors.text, result) with a **block builder**
- Block types:
  - `text` — textarea for paragraph content
  - `image` — file upload + label/caption
- Blocks are ordered, can be added/removed/reordered
- **Data format change:**
  ```json
  {
    "about": [
      { "type": "text", "content": "Paragraph 1..." },
      { "type": "image", "url": "uploads/img.jpg", "label": "Caption" },
      { "type": "text", "content": "Paragraph 2..." }
    ]
  }
  ```
- **Backward compatibility:** In `index.html` renderer, check if `about` is a string (old format) → wrap as single text block. If array (new format) → render each block.
- Same for `competitors.text` and `result`

**Rendering in index.html:**
- Text blocks → `<p>` tags
- Image blocks → `<figure>` with `<img>` + `<figcaption>`

---

## Feature 4: Lightbox for Portfolio Images

**Goal:** Click gallery image in case overlay → open full-size with navigation.

**Files changed:** `index.html` (CSS + JS)

**Implementation:**
- New lightbox overlay component (CSS + HTML + JS)
- Click on `.case-gallery-item` → open lightbox with full-size image
- Features:
  - Prev/Next navigation (← → arrows or swipe)
  - Close on: ✕ button, Escape key, click outside image
  - Image counter (e.g., "2 / 5")
  - Smooth transition animation
  - Keyboard navigation (← → Escape)
  - Loading spinner while image loads
- Collect all gallery images from current case for navigation

---

## Implementation Order

| Step | Feature | Depends on |
|------|---------|------------|
| 1 | Color picker | Nothing |
| 2 | Multi-file upload | Nothing |
| 3 | Inline images | Nothing (but touches same files) |
| 4 | Lightbox | Feature 3 (gallery rendering) |

All 4 are independent of each other (lightbox only reads existing gallery data, doesn't depend on how it was created).

## Files to Change

| File | Features |
|------|----------|
| `admin.html` | 1, 2, 3 |
| `index.html` | 3, 4 |

`admin_server.py` — NO changes needed (API already supports existing data model, inline images stored as JSON array inside the project object).

## Risks

1. **Backward compatibility** — existing projects must still render correctly
2. **Data migration** — old string format vs new array format for text blocks
3. **Performance** — multiple simultaneous uploads may hit browser limits
4. **Mobile** — lightbox must work on touch devices
