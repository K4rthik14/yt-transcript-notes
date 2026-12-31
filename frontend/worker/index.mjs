import { api } from "./api.mjs";

export default {
  fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (path.startsWith("/api/")) return api(request, env);
    const file = STATIC_FILES[path === "/" ? "/index.html" : path];
    if (!file) return new Response("Not found", { status: 404 });
    return new Response(
      Uint8Array.from(atob(file[1]), (c) => c.charCodeAt(0)),
      {
        headers: {
          "Content-Type": file[0],
          "Cache-Control": path.startsWith("/_next/static/")
            ? "public,max-age=31536000,immutable"
            : "no-cache",
        },
      },
    );
  },
};
