# Design System Guide

## Visual Identity

### Color Usage Guidelines

#### Primary Color - Deep Navy Blue (#0A2540)
**Usage:**
- Main navigation (sidebar background)
- Primary action buttons
- Headings and important text
- Brand elements

**Psychology:** Conveys trust, professionalism, and leadership authority

#### Secondary Color - Fresh Green (#2FBF71)
**Usage:**
- Success states and confirmations
- Positive metrics and KPIs
- "In Stock" and healthy status indicators
- Growth/positive trend indicators

**Psychology:** Associated with food freshness, growth, and operational health

#### Accent Color - Warm Orange (#F59E0B)
**Usage:**
- Warning states
- "Low Stock" alerts
- Attention-requiring items
- Call-to-action elements

**Psychology:** Draws attention without alarming, suggests action needed

#### Status Colors System

| Status | Color | Hex | Use Case |
|--------|-------|-----|----------|
| Success/OK | Green | #2FBF71 | In Stock, Completed, Passed Quality |
| Warning | Orange | #F59E0B | Low Stock, Delayed, Review Needed |
| Critical/Danger | Red | #EF4444 | Out of Stock, Failed, Expired |
| Info | Blue | #3B82F6 | In Progress, Processing, Neutral Info |

---

## Typography Scale

### Hierarchy

```
H1: 30px (1.875rem) - Bold - Page titles
H2: 24px (1.5rem) - Bold - Section headers
H3: 20px (1.25rem) - Bold - Card titles, subsections
Body: 16px (1rem) - Regular - Default text
Small: 14px (0.875rem) - Regular - Secondary text
XSmall: 12px (0.75rem) - Regular - Labels, captions
```

### Font Weights

- **Regular (400)**: Body text, descriptions
- **Medium (500)**: Emphasized text
- **Semibold (600)**: Subheadings, labels
- **Bold (700)**: Headings, important numbers

---

## Spacing System

Based on 4px grid for consistency:

```
1 unit  = 4px   - Tight spacing
2 units = 8px   - Small gaps
3 units = 12px  - Medium gaps
4 units = 16px  - Standard spacing
5 units = 20px  - Comfortable spacing
6 units = 24px  - Section spacing
8 units = 32px  - Large spacing
10 units = 40px - Extra large spacing
```

---

## Component Guidelines

### KPI Cards

**Purpose:** Display critical operational metrics at a glance

**Best Practices:**
- Keep titles short (2-4 words)
- Use large, readable numbers
- Include units when applicable
- Add trend indicators for time-series data
- Use status colors sparingly (left border only)

**Do:**
- "Total Stock" with "kg" unit
- "985" in large font
- Green left border for healthy metrics

**Don't:**
- Overcomplicate with charts
- Use multiple colors in one card
- Display more than one metric per card

### Tables

**Purpose:** Display operational data in scannable format

**Best Practices:**
- Always include search functionality
- Keep columns to 5-7 for readability
- Use badges for status columns
- Alternate row highlighting on hover
- Left-align text, right-align numbers

**Column Types:**
- Text: Left-aligned
- Numbers/Quantities: Right-aligned
- Status: Center-aligned with badges
- Dates: Left-aligned, consistent format

### Buttons

**Hierarchy:**
1. **Primary (Navy Blue)**: Main action on page (Save, Submit, Generate)
2. **Secondary (Green)**: Alternative positive actions (Update, Refresh)
3. **Outline**: Neutral actions (Cancel, View Details)
4. **Danger (Red)**: Destructive actions (Delete, Remove)

**Sizing:**
- Small: Inline actions, table actions
- Medium: Standard forms, dialogs
- Large: Hero actions, important CTAs

### Badges

**Usage:**
- Inventory status (In Stock, Low Stock, Critical)
- Production status (In Progress, Completed, Delayed)
- Quality status (Passed, Failed, Under Review)

**Styling:**
- Always uppercase
- Short text (1-2 words max)
- Consistent padding
- Subtle background colors

### Forms

**Best Practices:**
- Always label inputs clearly
- Mark required fields with red asterisk
- Provide inline validation errors
- Group related fields
- Use appropriate input types

**Validation States:**
- Default: Grey border
- Focus: Navy blue border
- Error: Red border + error message below
- Disabled: Grey background, reduced opacity

---

## Layout Principles

### Dashboard Structure

```
┌─────────────┬──────────────────────────────────┐
│             │ Topbar (Company + Role)          │
│  Sidebar    ├──────────────────────────────────┤
│             │                                  │
│  Fixed      │   Main Content Area              │
│  260px      │   - KPI Cards Grid               │
│             │   - Data Tables                  │
│             │   - Forms                        │
│             │                                  │
└─────────────┴──────────────────────────────────┘
```

### Grid System

**KPI Cards:**
- Use CSS Grid with auto-fit
- Minimum card width: 250px
- Gap between cards: 24px (6 units)
- Maximum 4 cards per row on large screens

**Content Width:**
- Maximum width: 1600px
- Center-aligned on large screens
- Padding: 32px (8 units) on sides

### White Space

**Purpose:** Reduce cognitive load, improve scannability

**Guidelines:**
- Card padding: 24px (6 units)
- Section spacing: 32px (8 units)
- Element spacing: 16px (4 units)
- Tight spacing: 8px (2 units)

---

## User Experience Principles

### For Executives

**Goals:** Quick overview, high-level metrics, trend spotting

**Design Approach:**
- Large KPI cards at top
- Minimal text, maximum data
- Clear status indicators
- One-click report generation

### For Factory/Store Users

**Goals:** Task completion, data entry, status checking

**Design Approach:**
- Simple navigation (5 main items)
- Large touch targets (mobile-friendly)
- Clear labels and instructions
- Immediate feedback on actions

### Accessibility

**Requirements:**
- Minimum contrast ratio: 4.5:1 for text
- Touch target size: Minimum 44x44px
- Keyboard navigation support
- Screen reader friendly labels

---

## Do's and Don'ts

### Do ✓

- Use consistent spacing from the design system
- Stick to the defined color palette
- Maintain clear visual hierarchy
- Keep interfaces clean and uncluttered
- Use status colors consistently
- Provide clear feedback on user actions
- Make data scannable (tables, grids)

### Don't ✗

- Add animations or decorative transitions
- Use colors outside the defined palette
- Create marketing-style visuals
- Clutter the interface with unnecessary elements
- Use multiple chart types on one screen
- Make users guess the meaning of icons without labels
- Hide critical information in dropdowns

---

## Responsive Behavior

### Breakpoints

```
Mobile:  < 768px  - Single column, stacked layout
Tablet:  768-1024px - 2 columns, simplified nav
Desktop: > 1024px - Full layout with sidebar
```

### Mobile Adaptations

- Sidebar collapses to hamburger menu
- KPI cards stack vertically
- Tables scroll horizontally
- Forms maintain full width
- Topbar shows abbreviated info

---

## Implementation Notes

### CSS Custom Properties

All design tokens are available as CSS variables:

```css
var(--color-primary)
var(--color-secondary)
var(--spacing-4)
var(--font-size-base)
var(--border-radius-md)
```

### Component Composition

Build complex UIs by composing simple components:

```jsx
<Card title="Inventory">
  <Table columns={...} data={...} />
</Card>
```

### State Management

- Keep UI state local to components
- Lift state only when necessary
- Use clear prop naming conventions

---

## Future Considerations

### Phase 2 Enhancements (if needed)

- Print-friendly report layouts
- PDF export functionality
- Basic data visualization (bar charts only)
- Bulk action capabilities in tables
- Advanced filtering options

### Scalability

- Design system supports additional status colors
- Component library can be extended
- Layout adapts to additional sidebar items
- Table component supports custom renderers
