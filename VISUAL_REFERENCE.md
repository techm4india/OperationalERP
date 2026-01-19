# Visual Reference Guide

## Color Palette Overview

### Primary Colors

```
┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│  DEEP NAVY BLUE - #0A2540                                          │
│  Trust, Leadership                                                  │
│                                                                     │
│  USE FOR: Sidebar, Primary buttons, Headings, Brand elements       │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│  FRESH GREEN - #2FBF71                                             │
│  Food, Operations, Growth                                          │
│                                                                     │
│  USE FOR: Success states, In Stock, Active indicators              │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│  WARM ORANGE - #F59E0B                                             │
│  Alerts, Actions                                                   │
│                                                                     │
│  USE FOR: Warnings, Low Stock, Attention needed                    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Background & Text

```
Background:  #F8FAFC  (Light Grey/White) - Page background
Surface:     #FFFFFF  (White) - Cards, forms, tables
Text:        #1F2933  (Dark Charcoal) - Primary text
Secondary:   #52606D  (Grey) - Secondary text
Tertiary:    #7C8894  (Light Grey) - Captions, metadata
```

### Status Colors

```
SUCCESS  ●  #2FBF71  (Green)   → In Stock, Completed, Passed
WARNING  ●  #F59E0B  (Orange)  → Low Stock, Delayed, Review
DANGER   ●  #EF4444  (Red)     → Critical, Failed, Expired
INFO     ●  #3B82F6  (Blue)    → Processing, In Progress
```

---

## Component Visual Examples

### KPI Cards

```
┌────────────────────────────────┐
│ TOTAL STOCK                ↑5% │  ← Status trend (optional)
│                                │
│         985                    │  ← Large value (36px)
│         kg                     │  ← Unit (18px)
│                                │
│ All raw materials              │  ← Subtitle (14px)
│                                │
└────────────────────────────────┘
  ↑ Green left border (success)


┌────────────────────────────────┐
│ EXPIRY ALERTS                  │
│                                │
│          3                     │
│                                │
│ Items expiring in 30 days      │
│                                │
└────────────────────────────────┘
  ↑ Orange left border (warning)


┌────────────────────────────────┐
│ QUALITY ISSUES                 │
│                                │
│          2                     │
│                                │
│ Requires attention             │
│                                │
└────────────────────────────────┘
  ↑ Red left border (danger)
```

### Buttons

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   PRIMARY    │  │  SECONDARY   │  │   DANGER     │  │   OUTLINE    │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
  Navy #0A2540      Green #2FBF71     Red #EF4444      Transparent
  White text        White text        White text       Navy border

Sizes:
┌────────────┐     Small  (12px padding)
│   MEDIUM   │     Medium (16px padding) ← Default
└────────────┘     
┌──────────────┐   Large  (20px padding)
│    LARGE     │
└──────────────┘
```

### Badges

```
[IN STOCK]      ← Green background (#2FBF71 15%)
                  Green text (#1e8e56)

[LOW STOCK]     ← Orange background (#F59E0B 15%)
                  Orange text (#b45309)

[CRITICAL]      ← Red background (#EF4444 15%)
                  Red text (#b91c1c)

[IN PROGRESS]   ← Blue background (#3B82F6 15%)
                  Blue text (#1e40af)
```

### Tables

```
┌──────────────────────────────────────────────────────────────────────┐
│ Inventory Overview                                    [View All]     │
├──────────────────────────────────────────────────────────────────────┤
│ Search: [____________________]                                       │
├────────────┬─────────────┬──────────┬─────────────┬─────────────────┤
│ ITEM NAME  │ CATEGORY    │ QUANTITY │ STATUS      │ EXPIRY DATE     │  ← Header
├────────────┼─────────────┼──────────┼─────────────┼─────────────────┤    Grey bg
│ Wheat      │ Raw Mat.    │ 450 kg   │ [IN STOCK]  │ 2026-06-15      │
│ Sugar      │ Raw Mat.    │ 120 kg   │ [LOW STOCK] │ 2026-12-20      │  ← Hover: 
│ Milk       │ Raw Mat.    │ 25 kg    │ [CRITICAL]  │ 2026-02-10      │    Light grey
└────────────┴─────────────┴──────────┴─────────────┴─────────────────┘

Features:
- Search box (300px width)
- Uppercase headers
- Badge status indicators
- Hover row highlight
- Responsive horizontal scroll
```

### Forms

```
┌────────────────────────────────────────┐
│ Add New Item                           │
├────────────────────────────────────────┤
│                                        │
│ Item Name *                            │  ← Label (14px, semibold)
│ ┌────────────────────────────────────┐ │     Red asterisk for required
│ │ Enter item name...                 │ │
│ └────────────────────────────────────┘ │  ← Input (16px padding)
│                                        │     Grey border → Navy on focus
│ Category                               │
│ ┌────────────────────────────────────┐ │
│ │ Select...                       ▼  │ │  ← Dropdown
│ └────────────────────────────────────┘ │
│                                        │
│ Notes                                  │
│ ┌────────────────────────────────────┐ │
│ │                                    │ │  ← Textarea
│ │                                    │ │
│ │                                    │ │
│ └────────────────────────────────────┘ │
│                                        │
│ ⚠ This field is required               │  ← Error message (red, 12px)
│                                        │
│ ┌──────────┐  ┌──────────┐            │
│ │  SUBMIT  │  │  CANCEL  │            │  ← Buttons
│ └──────────┘  └──────────┘            │
│                                        │
└────────────────────────────────────────┘
```

### Cards

```
┌─────────────────────────────────────────────────────────────┐
│ Card Title                                    [Action Button]│  ← Header
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Card Content Area                                          │  ← Body
│  - Can contain any components                               │    (24px padding)
│  - Tables, forms, text, etc.                                │
│  - White background                                         │
│  - Subtle shadow                                            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Layout Components

### Sidebar

```
┌──────────────────────┐
│                      │
│  FoodERP             │  ← Logo (24px, bold)
│  Operations          │     Subtitle (14px)
│                      │
├──────────────────────┤
│                      │
│  📊 Dashboard        │  ← Active item
│  ▌                   │     Green left border
│                      │
│  📦 Inventory        │
│                      │  ← Hover: lighter bg
│  🏭 Production       │
│                      │
│  ✓  Quality          │
│                      │
│  📄 Reports          │
│                      │
│                      │
│         ...          │
│                      │
├──────────────────────┤
│  ┌──┐               │
│  │JD│ John Doe      │  ← User info
│  └──┘ Plant Manager │     Avatar + role
│                      │
└──────────────────────┘

Width: 260px
Background: Navy #0A2540
Text: White / 80% white
Height: 100vh (full)
```

### Topbar

```
┌──────────────────────────────────────────────────────────────────────┐
│                                                                      │
│  FreshFood Manufacturing Co.              ROLE: Plant Manager       │
│                                           LAST UPDATED: 10:34 AM    │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘

Height: 64px
Background: White
Border-bottom: 1px grey
Position: Fixed top
Left margin: 260px (sidebar width)
```

---

## Typography Showcase

```
H1 - Page Title (30px, Bold)
Primary page headings, dashboard title

H2 - Section Header (24px, Bold)  
Major section divisions

H3 - Subsection (20px, Bold)
Card titles, subsections

Body Text (16px, Regular)
Default text size for content, descriptions, and general reading

Small Text (14px, Regular)
Secondary information, table cells, form labels

Extra Small (12px, Regular)
Captions, metadata, timestamps
```

### Font Weights

```
REGULAR   (400) → Body text
MEDIUM    (500) → Emphasized text
SEMIBOLD  (600) → Form labels, table headers
BOLD      (700) → Headings, KPI values
```

---

## Spacing Visual Guide

```
Spacing-1 (4px):   ▬
Spacing-2 (8px):   ▬▬
Spacing-3 (12px):  ▬▬▬
Spacing-4 (16px):  ▬▬▬▬
Spacing-5 (20px):  ▬▬▬▬▬
Spacing-6 (24px):  ▬▬▬▬▬▬
Spacing-8 (32px):  ▬▬▬▬▬▬▬▬
Spacing-10 (40px): ▬▬▬▬▬▬▬▬▬▬

Usage:
- spacing-2: Label to input
- spacing-3: Button padding (vertical)
- spacing-4: Standard element gaps
- spacing-5: Form field margins
- spacing-6: Card padding, KPI card gaps
- spacing-8: Section spacing, content padding
```

---

## Border Radius

```
Small (4px):   ┌─┐    Badges, small elements
               └─┘

Medium (6px):  ┌──┐   Buttons, inputs
               └──┘

Large (8px):   ┌───┐  Cards, KPI cards
               └───┘

XLarge (12px): ┌────┐ Modals, large containers
               └────┘
```

---

## Shadow Levels

```
Small:     Subtle lift - Tables, inputs
           shadow: 0 1px 2px rgba(0,0,0,0.05)

Medium:    Standard elevation - Cards, dropdowns
           shadow: 0 4px 6px rgba(0,0,0,0.1)

Large:     Prominent lift - Modals, popovers
           shadow: 0 10px 15px rgba(0,0,0,0.1)
```

---

## Icon System

Using Unicode/Emoji for MVP (simple, no library needed):

```
📊  Dashboard
📦  Inventory
🏭  Production
✓   Quality (checkmark)
📄  Reports
👤  User
↑   Trend up
↓   Trend down
⚠   Warning
✕   Error/Delete
🔍  Search
+   Add
```

---

## State Indicators

### Input States

```
DEFAULT:  ┌─────────────────┐  Grey border
          │                 │
          └─────────────────┘

FOCUS:    ┌─────────────────┐  Navy border
          │ |               │  (thicker)
          └─────────────────┘

ERROR:    ┌─────────────────┐  Red border
          │                 │  + Error message below
          └─────────────────┘
          ⚠ This field is required

DISABLED: ┌─────────────────┐  Grey background
          │                 │  Reduced opacity
          └─────────────────┘
```

### Button States

```
DEFAULT:   [  PRIMARY  ]     Navy background
HOVER:     [  PRIMARY  ]     Lighter navy
ACTIVE:    [  PRIMARY  ]     Darker navy (pressed)
DISABLED:  [  PRIMARY  ]     50% opacity, no interaction
```

---

## Real-World Example: Dashboard Layout

```
┌────────────┬──────────────────────────────────────────────────────┐
│            │  FreshFood Manufacturing Co.    Role: Plant Manager  │
│  FoodERP   ├──────────────────────────────────────────────────────┤
│  Ops       │                                                       │
│            │  Dashboard                                            │
├────────────┤  Welcome back! Here's what's happening today.         │
│            │                                                       │
│ 📊 Dash    │  ┏━━━━━━━┓ ┏━━━━━━━┓ ┏━━━━━━━┓ ┏━━━━━━━┓          │
│            │  ┃ STOCK ┃ ┃EXPIRY ┃ ┃PRODUC-┃ ┃QUALITY┃          │
│ 📦 Inv     │  ┃       ┃ ┃ALERTS ┃ ┃ TION  ┃ ┃ISSUES ┃          │
│            │  ┃  985  ┃ ┃   3   ┃ ┃ 1,780 ┃ ┃   2   ┃          │
│ 🏭 Prod    │  ┃  kg   ┃ ┃       ┃ ┃ units ┃ ┃       ┃          │
│            │  ┗━━━━━━━┛ ┗━━━━━━━┛ ┗━━━━━━━┛ ┗━━━━━━━┛          │
│ ✓ Qual     │                                                       │
│            │  ┌───────────────────────────────────────────────┐  │
│ 📄 Rep     │  │ Inventory Overview            [View All]      │  │
│            │  ├───────────────────────────────────────────────┤  │
│            │  │ Search: [______]                              │  │
│            │  ├─────┬────────┬────────┬──────────┬──────────┤  │
│            │  │Item │Category│Quantity│  Status  │  Expiry  │  │
│   ...      │  ├─────┼────────┼────────┼──────────┼──────────┤  │
│            │  │Wheat│Raw Mat │ 450 kg │[IN STOCK]│2026-06-15│  │
│            │  │Sugar│Raw Mat │ 120 kg │[LOW ST.] │2026-12-20│  │
│ ┌──┐      │  └─────┴────────┴────────┴──────────┴──────────┘  │
│ │JD│ John │                                                       │
│ └──┘Mgr.  │  ┌───────────────────────────────────────────────┐  │
│            │  │ Production Schedule           [Manage]        │  │
└────────────┴  │ ... more tables ...                          │  │
260px           └──────────────────────────────────────────────┘  │
                                                                   │
                Max width: 1600px, Centered                        │
                └────────────────────────────────────────────────┘
```

---

## Responsive Breakpoints

```
DESKTOP (> 1024px)
┌──────┬────────────────────────────┐
│      │                            │
│ Side │  Full layout               │
│ bar  │  Topbar + Content          │
│      │  KPI: 4 columns            │
└──────┴────────────────────────────┘

TABLET (768px - 1024px)
┌─────────────────────────────────────┐
│ [≡] Topbar                         │
├─────────────────────────────────────┤
│  KPI: 2 columns                     │
│  ┌──────────┐  ┌──────────┐        │
│  │  Card 1  │  │  Card 2  │        │
│  └──────────┘  └──────────┘        │
│  ┌──────────┐  ┌──────────┐        │
│  │  Card 3  │  │  Card 4  │        │
│  └──────────┘  └──────────┘        │
└─────────────────────────────────────┘

MOBILE (< 768px)
┌───────────────────┐
│ [≡] Topbar       │
├───────────────────┤
│  KPI: 1 column    │
│  ┌─────────────┐  │
│  │   Card 1    │  │
│  └─────────────┘  │
│  ┌─────────────┐  │
│  │   Card 2    │  │
│  └─────────────┘  │
└───────────────────┘
```

---

## Print Styles (Future)

When implementing print:

- Remove sidebar and topbar
- Full width content
- Black text on white background
- Remove shadows and borders (except table borders)
- Page breaks after major sections

---

## Accessibility Features

```
✓ Minimum contrast ratio: 4.5:1
✓ Touch targets: 44x44px minimum
✓ Keyboard navigation support
✓ Focus indicators (navy border)
✓ Screen reader labels
✓ Semantic HTML (header, nav, main, table, form)
```

---

This visual reference serves as a quick lookup for implementing the design system consistently across all pages and components.
