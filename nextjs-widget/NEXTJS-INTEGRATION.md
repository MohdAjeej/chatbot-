# Migrating the chatbot widget from WordPress to Next.js / React

## What changes, what doesn't

- **`backend-python/`** — no code changes needed. It's a plain FastAPI HTTP API;
  it has no idea whether the frontend is WordPress, Next.js, or anything else.
- **`widget/chat-widget.js` + `.css`** — replaced by the React component below
  (`ChatWidget.jsx` + `ChatWidget.module.css`), same behavior, same look.
- **`wordpress-integration/`** (`shortcode.php`, `snippet-loader.php`) — no
  longer needed at all; delete/ignore them once you're off WordPress.

## 1. Add the files to your Next.js project

Copy into your project:
```
components/ChatWidget.jsx
components/ChatWidget.module.css
```

## 2. Set the backend URL as an env var

In your Next.js project's `.env.local`:
```
NEXT_PUBLIC_CHATBOT_BACKEND_URL=https://your-backend.up.railway.app/api
NEXT_PUBLIC_PRIVACY_POLICY_URL=https://yourdomain.com/privacy-policy
```
(Both values are public URLs and must be prefixed `NEXT_PUBLIC_` so they are
available in the browser. Set the policy URL to the privacy page that applies
to your site.)

## 3. Mount the widget site-wide

**App Router** (`app/layout.tsx` or `app/layout.jsx`):
```jsx
import ChatWidget from "@/components/ChatWidget";

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        {children}
        <ChatWidget label="Chat with us" />
      </body>
    </html>
  );
}
```

**Pages Router** (`pages/_app.jsx`):
```jsx
import ChatWidget from "@/components/ChatWidget";

export default function App({ Component, pageProps }) {
  return (
    <>
      <Component {...pageProps} />
      <ChatWidget label="Chat with us" />
    </>
  );
}
```

That's it — it renders as a fixed floating button on every page, same as
before.

When a visitor opens the widget, it shows a privacy notice and collects name,
mobile number, and email as chat bubbles before enabling AI chat. The widget
stores only a random session ID in local storage and resumes the server-side
onboarding state after a refresh. Keep the backend and updated widget deployed
together: the `/api/chat` endpoint now requires a completed session ID.

## 4. Update the backend's CORS setting

In `backend-python/.env` on your deployed backend, update:
```
ALLOWED_ORIGIN=https://your-new-nextjs-domain.com
```
While testing locally, you can temporarily set it to your local dev URL
(e.g. `http://localhost:3000`) or `*`, then switch it back to the real
domain before going live. Restart/redeploy the backend after changing this.

## 5. Local end-to-end test

1. Backend: `cd backend-python && python -m uvicorn app.main:app --reload --port 3001`
   (make sure `.env` has `ALLOWED_ORIGIN=http://localhost:3000`)
2. Next.js: `NEXT_PUBLIC_CHATBOT_BACKEND_URL=http://localhost:3001/api npm run dev`
   (or set it in `.env.local` as shown above)
3. Open `http://localhost:3000`, click the chat button, send a message.

## Notes on the port

- State (`messages`, typing indicator) is now React state instead of DOM
  manipulation — visuals and API contract (`POST {backendUrl}/chat` with
  `{ message, history }`, response `{ reply, images }`) are unchanged.
- Conversation `history` sent to the backend is still capped at the last 10
  entries, same as the original widget.
- If you use `next/image` elsewhere and want the message images to go
  through Next's image optimizer, swap the `<img>` in `ChatWidget.jsx` for
  `next/image` — left as a plain `<img>` here since image URLs are
  arbitrary/external and may not be in your `next.config.js` allowed list.
