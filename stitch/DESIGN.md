# Design System Specification: The Culinary Curator

## 1. Overview & Creative North Star
**Creative North Star: "The Gastronomic Gallery"**

This design system moves beyond the utility of a standard food delivery app to create a high-end editorial experience. We treat food not as a commodity, but as art. By leveraging a "Gastronomic Gallery" approach, we prioritize high-impact imagery, intentional asymmetry, and a "No-Line" philosophy that allows content to breathe. 

The aesthetic is characterized by **Liquid Sophistication**: ultra-rounded corners that feel organic, a search-centric interface that anticipates user intent, and a tonal layering system that replaces rigid grids with soft, overlapping surfaces. We aim for a "playful professional" vibe where the interface is invisible, and the food is the protagonist.

---

## 2. Colors & Surface Philosophy

The color palette is anchored in a vibrant, appetizing red, balanced by a sophisticated range of pink-tinted neutrals that prevent the UI from feeling "clinical."

### The "No-Line" Rule
**Explicit Instruction:** Designers are prohibited from using 1px solid borders for sectioning. Structural boundaries must be defined solely through:
1.  **Background Color Shifts:** Placing a `surface-container-low` card against a `surface` background.
2.  **Tonal Transitions:** Using the hierarchy of `surface-container` tiers to denote containment.
3.  **Negative Space:** Utilizing the spacing scale to create groupings.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers, like stacked sheets of fine, semi-transparent paper.
*   **Base:** `surface` (#fff4f4) – The canvas for the entire experience.
*   **Layer 1:** `surface-container-low` (#ffecee) – Used for large grouping areas or page sections.
*   **Layer 2 (The Hero):** `surface-container-lowest` (#ffffff) – Reserved for the most important interactive cards (e.g., a featured restaurant).
*   **Layer 3 (Floating):** `surface-bright` (#fff4f4) – For high-elevation elements like floating search bars or navigation docks.

### The "Glass & Gradient" Rule
To add "soul" to the digital interface:
*   **Glassmorphism:** Use `surface-container` colors at 80% opacity with a `24px` backdrop-blur for floating headers or sticky "Add to Cart" bars.
*   **Signature Textures:** Main CTAs should utilize a subtle linear gradient from `primary` (#b6112a) to `primary-container` (#ff7576) at a 135-degree angle to create a "lustrous" finish that mimics fresh ingredients.

---

## 3. Typography: Editorial Authority

We use a dual-typeface system to balance personality with extreme readability.

*   **Display & Headlines (Plus Jakarta Sans):** A modern, geometric sans-serif with a playful "ink-trap" quality. Use `display-lg` for category hero sections and `headline-md` for restaurant names. These should always have a tight letter-spacing (-0.02em) to feel premium.
*   **Body & Titles (Be Vietnam Pro):** A highly legible, professional sans-serif. It provides the "trustworthy" counterweight to the playful headers.
*   **Hierarchy as Identity:** Use high-contrast sizing. A `display-sm` category title should sit confidently near `body-sm` metadata to create an editorial, magazine-like layout rather than a standard list.

---

## 4. Elevation & Depth

### The Layering Principle
Forget shadows; use **Tonal Layering**. To make a card pop, don't reach for a drop shadow first—place a `surface-container-highest` element on top of a `surface` background.

### Ambient Shadows
When a physical "lift" is required (e.g., a floating search bar):
*   **Shadow Color:** Use a tinted shadow based on `on-surface` (#4c212c) at 6% opacity.
*   **Blur/Spread:** Use large blur values (32px to 48px) with 0 spread to mimic natural, diffused ambient light.

### The "Ghost Border" Fallback
If accessibility requires a border (e.g., in a high-glare environment), use the **Ghost Border**: `outline-variant` (#dc9ca8) at **15% opacity**. Never use a 100% opaque border.

---

## 5. Components

### Search-Centric Navigation
*   **The "Omni-Search" Bar:** A `xl` (3rem) rounded container using `surface-container-lowest`. It should feature a glassmorphic blur and a subtle `primary` tint on the search icon. It is the anchor of the experience.
*   **Category Orbs:** Appetizing food imagery masked in `lg` (2rem) rounded squares. Use asymmetrical sizing—the "Trending" category should be 1.5x larger than others.

### Buttons
*   **Primary:** Gradient-filled (`primary` to `primary-container`), `full` (pill) roundedness, white text.
*   **Secondary:** `surface-container-highest` background with `primary` text. No border.
*   **Interaction:** On hover, the button should "settle" (scale to 98%) rather than lift, giving a tactile, physical feel.

### Cards (The "Gourmet" Card)
*   **Styling:** Radius `lg` (2rem). Overlapping imagery that breaks the container boundary slightly (intentional asymmetry).
*   **No Dividers:** Never use lines to separate price, rating, or time. Use `title-sm` for the name and `label-md` with `on-surface-variant` color for metadata, separated by 12px of horizontal space.

### Chips
*   **Filter Chips:** `md` (1.5rem) roundedness. `surface-container-low` when inactive; `primary` background with `on-primary` text when active.

---

## 6. Do’s and Don’ts

### Do:
*   **Do** use "Appetite Priming": Ensure every food image is color-corrected to look warm and saturated.
*   **Do** use white space as a structural element. If in doubt, add 8px more padding.
*   **Do** lean into the `xl` (3rem) corner radius for hero containers to emphasize the "friendly" brand vibe.

### Don’t:
*   **Don’t** use pure black (#000000) for text. Use `on-surface` (#4c212c) to keep the layout feeling warm and organic.
*   **Don’t** use standard "Material Design" shadows. They feel too "software-like" for a culinary experience.
*   **Don’t** use 90-degree corners. Even for small elements like checkboxes, use a `sm` (0.5rem) radius minimum.
*   **Don’t** use dividers. If two elements feel cluttered, increase the background color contrast or the physical distance between them.