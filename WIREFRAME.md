# Dashboard Wireframe & Layout

## Desktop Layout (Full View)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ SIDEBAR (260px)      │ TOPBAR (Full Width - 64px height)                  │
│ ──────────────────── │ ─────────────────────────────────────────────────── │
│                      │                                                     │
│ ┌─────────────────┐  │  FreshFood Manufacturing Co.        Role: Plant    │
│ │   FoodERP       │  │                                     Manager         │
│ │   Operations    │  │                            Last Updated: 10:34 AM  │
│ └─────────────────┘  │                                                     │
│                      ├─────────────────────────────────────────────────────┤
│ ┌─────────────────┐  │                                                     │
│ │ 📊 Dashboard    │◄─┤  MAIN CONTENT AREA                                 │
│ └─────────────────┘  │                                                     │
│ ┌─────────────────┐  │  ┌──────────────────────────────────────────────┐  │
│ │ 📦 Inventory    │  │  │ Dashboard                                    │  │
│ └─────────────────┘  │  │ Welcome back! Here's what's happening today. │  │
│ ┌─────────────────┐  │  └──────────────────────────────────────────────┘  │
│ │ 🏭 Production   │  │                                                     │
│ └─────────────────┘  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐             │
│ ┌─────────────────┐  │  │ KPI  │ │ KPI  │ │ KPI  │ │ KPI  │             │
│ │ ✓ Quality       │  │  │ Card │ │ Card │ │ Card │ │ Card │             │
│ └─────────────────┘  │  │  1   │ │  2   │ │  3   │ │  4   │             │
│ ┌─────────────────┐  │  └──────┘ └──────┘ └──────┘ └──────┘             │
│ │ 📄 Reports      │  │                                                     │
│ └─────────────────┘  │  ┌─────────────────────────────────────────────┐  │
│                      │  │ Inventory Overview                          │  │
│                      │  ├─────────────────────────────────────────────┤  │
│                      │  │ Search: [____________]                      │  │
│         ...          │  ├──────┬─────────┬─────────┬────────┬────────┤  │
│                      │  │ Item │ Category│ Quantity│ Status │ Expiry │  │
│ ┌─────────────────┐  │  ├──────┼─────────┼─────────┼────────┼────────┤  │
│ │   👤 JD         │  │  │ ...  │   ...   │   ...   │  ...   │  ...   │  │
│ │ John Doe        │  │  │ ...  │   ...   │   ...   │  ...   │  ...   │  │
│ │ Plant Manager   │  │  │ ...  │   ...   │   ...   │  ...   │  ...   │  │
│ └─────────────────┘  │  └──────┴─────────┴─────────┴────────┴────────┘  │
│                      │                                                     │
└────────────────────────────────────────────────────────────────────────────┘
```

## Component Breakdown

### 1. Sidebar (Fixed Left - 260px)

```
┌──────────────────────┐
│  LOGO AREA           │
│  ─────────────       │
│  FoodERP             │ ← Brand name (24px, Bold)
│  Operations          │ ← Subtitle (14px)
├──────────────────────┤
│                      │
│  NAVIGATION MENU     │
│  ─────────────       │
│  📊 Dashboard        │ ← Active (highlighted)
│  📦 Inventory        │
│  🏭 Production       │
│  ✓  Quality          │
│  📄 Reports          │
│                      │
│       ...            │
│                      │
├──────────────────────┤
│  USER INFO           │
│  ─────────────       │
│  [JD] John Doe       │ ← Avatar + Name
│       Plant Manager  │ ← Role
└──────────────────────┘
```

**Styling:**
- Background: Deep Navy Blue (#0A2540)
- Text: White / White 80% opacity
- Active item: Green left border (#2FBF71)
- Hover: Lighter navy background

### 2. Topbar (Fixed Top - 64px)

```
┌────────────────────────────────────────────────────────────────┐
│ FreshFood Manufacturing Co.              Role: Plant Manager   │
│                                          Last Updated: 10:34 AM │
└────────────────────────────────────────────────────────────────┘
```

**Layout:**
- Left: Company name (20px, Bold, Navy)
- Right: User role + timestamp
- Background: White
- Border-bottom: Light grey

### 3. KPI Cards Grid

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ TOTAL STOCK  │  │ EXPIRY       │  │ TODAY'S      │  │ QUALITY      │
│              │  │ ALERTS       │  │ PRODUCTION   │  │ ISSUES       │
│     985      │  │     3        │  │   1,780      │  │     2        │
│     kg   ↑5% │  │              │  │   units ↑12% │  │              │
│              │  │              │  │              │  │              │
│ All raw...   │  │ Items exp... │  │ Across al... │  │ Requires ... │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
   ↑ Green          ↑ Orange          ↑ Green           ↑ Red
   border           border            border            border
```

**Card Structure:**
- Title: 12px, uppercase, grey
- Value: 36px, bold, dark
- Unit: 18px, medium, grey
- Subtitle: 14px, grey
- Status: Colored left border (4px)

### 4. Data Tables

```
┌─────────────────────────────────────────────────────────────────┐
│ Inventory Overview                              [View All]      │
├─────────────────────────────────────────────────────────────────┤
│ Search: [_____________________________]                         │
├─────────┬────────────┬──────────┬────────────┬─────────────────┤
│ Item    │ Category   │ Quantity │ Status     │ Expiry Date     │
├─────────┼────────────┼──────────┼────────────┼─────────────────┤
│ Wheat   │ Raw Mat.   │ 450 kg   │ [In Stock] │ 2026-06-15      │
│ Sugar   │ Raw Mat.   │ 120 kg   │ [Low Stock]│ 2026-12-20      │
│ Milk    │ Raw Mat.   │ 25 kg    │ [Critical] │ 2026-02-10      │
└─────────┴────────────┴──────────┴────────────┴─────────────────┘
         [Hover: Light grey background]
```

**Table Features:**
- Header: Grey background, uppercase labels
- Rows: Hover highlight
- Status: Badge components (colored)
- Search: Top-left, 300px width

### 5. Form Layout

```
┌─────────────────────────────────────────────┐
│ Add New Item                                │
├─────────────────────────────────────────────┤
│                                             │
│ Item Name *                                 │
│ [_________________________________]         │
│                                             │
│ Category                                    │
│ [Select...                     ▼]          │
│                                             │
│ Quantity *                                  │
│ [_________________________________]         │
│                                             │
│ Notes                                       │
│ ┌─────────────────────────────┐            │
│ │                             │            │
│ │                             │            │
│ └─────────────────────────────┘            │
│                                             │
│ [Submit]  [Cancel]                         │
└─────────────────────────────────────────────┘
```

**Form Elements:**
- Labels: 14px, semibold, dark
- Required: Red asterisk (*)
- Inputs: Full width, 16px padding
- Buttons: Right-aligned, gap between

## Responsive Behavior

### Tablet (768px - 1024px)

```
┌──────────────────────────┐
│ [☰] Topbar (Full Width)  │
├──────────────────────────┤
│                          │
│  KPI Cards (2 columns)   │
│  ┌────────┐  ┌────────┐  │
│  │ Card 1 │  │ Card 2 │  │
│  └────────┘  └────────┘  │
│  ┌────────┐  ┌────────┐  │
│  │ Card 3 │  │ Card 4 │  │
│  └────────┘  └────────┘  │
│                          │
│  Tables (Full Width)     │
│  Horizontal scroll       │
│                          │
└──────────────────────────┘
```

- Sidebar collapses to hamburger menu
- KPI cards: 2 columns
- Tables: Horizontal scroll

### Mobile (< 768px)

```
┌────────────────┐
│ [☰] Topbar     │
├────────────────┤
│                │
│ KPI Cards      │
│ (1 column)     │
│ ┌────────────┐ │
│ │   Card 1   │ │
│ └────────────┘ │
│ ┌────────────┐ │
│ │   Card 2   │ │
│ └────────────┘ │
│                │
│ Tables         │
│ (Scroll →)     │
│                │
└────────────────┘
```

- Single column layout
- Stacked KPI cards
- Simplified navigation

## Color Applications

### Status Indicators in Context

**Inventory Status:**
- ✓ Green Badge: "In Stock" (750+ kg)
- ⚠ Orange Badge: "Low Stock" (100-750 kg)
- ✕ Red Badge: "Critical" (< 100 kg)

**Production Status:**
- 🔵 Blue Badge: "In Progress"
- ✓ Green Badge: "Completed"
- ⚠ Orange Badge: "Delayed"

**Quality Status:**
- ✓ Green Badge: "Passed"
- ✕ Red Badge: "Failed"
- ⚠ Orange Badge: "Under Review"

## Interaction States

### Buttons

```
Default:    [Navy background, White text]
Hover:      [Lighter navy, White text]
Active:     [Darker navy, White text]
Disabled:   [Navy 50% opacity, White text]
```

### Table Rows

```
Default:    White background
Hover:      Light grey background (#F1F5F9)
Selected:   Navy 5% background (if selectable)
```

### Form Inputs

```
Default:    Grey border (#E2E8F0)
Focus:      Navy border (#0A2540)
Error:      Red border (#EF4444)
Disabled:   Grey background, 60% opacity
```

## Spacing Reference

```
Card padding:        24px (6 units)
Card gap:            24px (6 units)
Section spacing:     32px (8 units)
Content padding:     32px (8 units)
Element spacing:     16px (4 units)
Tight spacing:       8px (2 units)
Label-input gap:     8px (2 units)
```

## Measurement Guidelines

### Minimum Touch Targets

- Buttons: 44px height minimum
- Table rows: 48px height
- Form inputs: 44px height
- Sidebar items: 40px height

### Maximum Widths

- Content area: 1600px
- Form containers: 600px
- Search inputs: 300px
- Modal dialogs: 800px

## Z-Index Layers

```
Base:          0   - Normal content
Sidebar:     100   - Fixed sidebar
Topbar:      200   - Fixed topbar
Dropdown:    500   - Dropdown menus
Modal:      1000   - Modal overlays
```
