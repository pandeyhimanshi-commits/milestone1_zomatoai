"use client";

import { useState } from "react";
import styles from "./page.module.css";

const LOCALITIES = [
  "Banashankari",
  "Indiranagar",
  "Koramangala",
  "Jayanagar",
  "Whitefield",
  "HSR",
  "Malleshwaram",
  "Marathahalli",
  "BTM",
  "Brigade Road",
];

const CUISINES = [
  "North Indian",
  "Chinese",
  "Italian",
  "Mughlai",
  "South Indian",
  "Fast Food",
  "Biryani",
  "Street Food",
  "Cafe",
  "Desserts",
];

const STREAMLIT_APP_URL = (process.env.NEXT_PUBLIC_STREAMLIT_APP_URL || "").replace(/\/+$/, "");

const CAFE_PICKS = [
  {
    name: "Third Wave Coffee",
    area: "Koramangala",
    rating: "4.5",
    vibe: "Specialty coffee, work-friendly",
    image: "https://images.pexels.com/photos/302899/pexels-photo-302899.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    name: "Cafe Azzure",
    area: "Indiranagar",
    rating: "4.3",
    vibe: "Brunch and cozy seating",
    image: "https://images.pexels.com/photos/374885/pexels-photo-374885.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    name: "The Brew Room",
    area: "Jayanagar",
    rating: "4.4",
    vibe: "Calm ambience, all-day cafe",
    image: "https://images.pexels.com/photos/6267/menu-restaurant-vintage-table.jpg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    name: "Dyu Art Cafe",
    area: "HSR",
    rating: "4.2",
    vibe: "Outdoor courtyard and desserts",
    image: "https://images.pexels.com/photos/260922/pexels-photo-260922.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
];

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState([]);
  const [error, setError] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    const form = new FormData(event.currentTarget);
    const payload = {
      location: form.get("location"),
      max_budget: Number(form.get("max_budget")),
      cuisine: form.get("cuisine") ? [form.get("cuisine")] : [],
      min_rating: Number(form.get("min_rating") || 3.8),
      additional_preferences: form.get("prefs") || form.get("query") || "",
    };

    if (STREAMLIT_APP_URL) {
      const params = new URLSearchParams();
      params.set("location", String(payload.location || ""));
      params.set("max_budget", String(payload.max_budget || 1000));
      const cuisineVal = form.get("cuisine");
      if (cuisineVal) params.set("cuisine", String(cuisineVal));
      params.set("min_rating", String(payload.min_rating));
      const prefsVal = form.get("prefs");
      const queryVal = form.get("query");
      if (prefsVal) params.set("prefs", String(prefsVal));
      if (queryVal) params.set("query", String(queryVal));
      const url = `${STREAMLIT_APP_URL}?${params.toString()}`;
      window.open(url, "_blank", "noopener,noreferrer");
      setResult([]);
      setError("");
      setLoading(false);
      return;
    }

    try {
      const response = await fetch("/api/recommendations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        setError(data?.error || "Request failed.");
        setResult([]);
      } else {
        setResult(data?.recommendations || []);
      }
    } catch {
      setError("Could not connect to backend.");
      setResult([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.page}>
      <header className={styles.topbar}>
        <div className={styles.brand}>
          <span className={styles.brandWord}>Zomato</span> <small>AI</small>
        </div>
        <nav className={styles.nav}>
          <span className={styles.active}>Home</span>
          <span>Dining Out</span>
          <span>Delivery</span>
          <span>Profile</span>
        </nav>
      </header>

      <main className={styles.main}>
        <section className={styles.contentRow}>
          <section className={styles.stage}>
            <section className={styles.hero} />

            <section className={styles.picksSection}>
              <div className={styles.picksHeader}>
                <h2>Personalized Picks for You</h2>
                <p>Cafe options curated for your taste</p>
              </div>
              <div className={styles.picksGrid}>
                {CAFE_PICKS.map((cafe) => (
                  <article key={cafe.name} className={styles.pickCard}>
                    <img src={cafe.image} alt={cafe.name} />
                    <div className={styles.pickMeta}>
                      <strong>{cafe.name}</strong>
                      <span>{cafe.area}</span>
                      <p>{cafe.vibe}</p>
                    </div>
                    <em>{cafe.rating}</em>
                  </article>
                ))}
              </div>
            </section>

            <section className={styles.formBackdrop}>
              <section className={styles.panel}>
                <h1 className={styles.formTitle}>Find Your Perfect Meal with Zomato AI</h1>
                {STREAMLIT_APP_URL ? (
                  <p className={styles.formHint}>
                    Recommendations run on our Streamlit app. Submit opens it in a new tab with your choices prefilled.
                  </p>
                ) : null}
                <form onSubmit={handleSubmit}>
            <div className={styles.searchRow}>
              <input name="query" placeholder="Hi! What are you craving today?" />
              <button type="button" className={styles.sendBtn}>
                Send
              </button>
            </div>

            <div className={styles.chips}>
              <span>Italian</span>
              <span>Spicy</span>
              <span>Dessert</span>
              <span>Near Me</span>
            </div>

            <div className={styles.grid}>
              <label>
                Locality
                <select name="location" defaultValue={LOCALITIES[0]}>
                  <option value={LOCALITIES[0]}>
                    (e.g. Banashankari)
                  </option>
                  {LOCALITIES.map((item) => (
                    <option key={item} value={item}>
                      {item}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Cuisine
                <select name="cuisine" defaultValue="">
                  <option value="">Any cuisine</option>
                  {CUISINES.map((item) => (
                    <option key={item} value={item}>
                      {item}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Budget (Max for two)
                <input name="max_budget" type="number" defaultValue={1000} min={100} step={50} />
              </label>
              <label>
                Minimum rating
                <select name="min_rating" defaultValue="3.8">
                  <option value="3.5">3.5+</option>
                  <option value="3.8">3.8+</option>
                  <option value="4.0">4.0+</option>
                  <option value="4.2">4.2+</option>
                  <option value="4.5">4.5+</option>
                </select>
              </label>
              <label>
                Specific cravings
                <input name="prefs" placeholder="e.g. Biryani, Butter Chicken" />
              </label>
            </div>

            <details className={styles.moreOptions}>
              <summary>More options</summary>
            </details>

            <button type="submit" className={styles.cta} disabled={loading}>
              {loading ? "Loading..." : STREAMLIT_APP_URL ? "Open recommender (Streamlit)" : "Get Recommendations"}
            </button>
                </form>
              </section>
            </section>
          </section>

          <section className={styles.results}>
            <h3>Top Recommendations</h3>
            {error ? <p className={styles.error}>{error}</p> : null}
            {STREAMLIT_APP_URL && result.length === 0 && !error ? (
              <p className={styles.muted}>Use the form to open Streamlit; results show there after you submit.</p>
            ) : null}
            {!STREAMLIT_APP_URL && result.length === 0 && !error ? (
              <p className={styles.muted}>Recommendations appear here.</p>
            ) : null}
            {result.map((item, index) => (
              <article key={`${item.restaurant_id}-${index}`} className={styles.rec}>
                <strong>
                  {index + 1}. {item.restaurant_name}
                </strong>
                <p>
                  Rating {item.rating} | Cost {item.estimated_cost ?? "NA"}
                </p>
                <p>{item.explanation}</p>
              </article>
            ))}
          </section>
        </section>
      </main>

      <footer className={styles.footer}>
        <div className={styles.footerBrand}>
          <span className={styles.brandWord}>Zomato</span> <small>AI</small>
        </div>
        <div className={styles.socials}>
          <span className={styles.followText}>Follow us</span>
          <a href="#" aria-label="Facebook" className={`${styles.socialIcon} ${styles.facebook}`}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M22 12.07C22 6.51 17.52 2 12 2S2 6.51 2 12.07c0 5.02 3.66 9.17 8.44 9.93v-7.03H7.9v-2.9h2.54V9.85c0-2.52 1.49-3.92 3.78-3.92 1.1 0 2.25.2 2.25.2v2.48h-1.27c-1.25 0-1.64.78-1.64 1.58v1.9h2.8l-.45 2.9h-2.35V22c4.78-.76 8.44-4.91 8.44-9.93z" />
            </svg>
          </a>
          <a href="#" aria-label="Instagram" className={`${styles.socialIcon} ${styles.instagram}`}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M7.75 2h8.5A5.75 5.75 0 0 1 22 7.75v8.5A5.75 5.75 0 0 1 16.25 22h-8.5A5.75 5.75 0 0 1 2 16.25v-8.5A5.75 5.75 0 0 1 7.75 2zm8.37 1.72H7.88a4.16 4.16 0 0 0-4.16 4.16v8.24a4.16 4.16 0 0 0 4.16 4.16h8.24a4.16 4.16 0 0 0 4.16-4.16V7.88a4.16 4.16 0 0 0-4.16-4.16zm-4.12 3.65A4.63 4.63 0 1 1 7.37 12 4.63 4.63 0 0 1 12 7.37zm0 1.65A2.98 2.98 0 1 0 14.98 12 2.99 2.99 0 0 0 12 9.02zm5.1-2.33a1.08 1.08 0 1 1-1.08 1.08 1.08 1.08 0 0 1 1.08-1.08z" />
            </svg>
          </a>
          <a href="#" aria-label="Twitter" className={`${styles.socialIcon} ${styles.twitter}`}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M18.9 2H22l-6.77 7.74L23 22h-6.07l-4.75-6.19L6.75 22H3.64l7.24-8.27L1 2h6.22l4.29 5.66L18.9 2zm-1.06 18.2h1.69L6.3 3.7H4.49L17.84 20.2z" />
            </svg>
          </a>
          <a href="#" aria-label="WhatsApp" className={`${styles.socialIcon} ${styles.whatsapp}`}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M20.52 3.48A11.9 11.9 0 0 0 12.06 0C5.49 0 .16 5.33.16 11.9c0 2.09.54 4.13 1.58 5.94L0 24l6.36-1.67a11.83 11.83 0 0 0 5.7 1.46h.01c6.56 0 11.9-5.34 11.9-11.9a11.86 11.86 0 0 0-3.45-8.41zM12.07 21.8a9.9 9.9 0 0 1-5.05-1.38l-.36-.21-3.77.99 1.01-3.67-.24-.38A9.86 9.86 0 0 1 2.16 11.9c0-5.46 4.45-9.9 9.91-9.9a9.81 9.81 0 0 1 7.01 2.9 9.83 9.83 0 0 1 2.9 7c0 5.47-4.45 9.91-9.91 9.91zm5.43-7.43c-.3-.15-1.78-.88-2.06-.98-.27-.1-.47-.15-.66.15-.2.3-.76.98-.93 1.18-.17.2-.35.22-.65.08-.3-.15-1.26-.46-2.4-1.48a8.95 8.95 0 0 1-1.66-2.06c-.17-.3-.02-.46.13-.6.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.38-.02-.53-.08-.15-.67-1.62-.91-2.22-.24-.58-.49-.5-.66-.5h-.57c-.2 0-.53.08-.81.38s-1.06 1.03-1.06 2.52 1.08 2.93 1.23 3.13c.15.2 2.12 3.24 5.14 4.54.72.31 1.28.5 1.72.64.72.23 1.37.2 1.89.12.58-.09 1.78-.73 2.03-1.44.25-.71.25-1.31.18-1.44-.07-.13-.27-.2-.57-.35z" />
            </svg>
          </a>
        </div>
      </footer>
    </div>
  );
}
