import { createServer } from "node:http";
import worker from "../dist/server/index.js";

createServer(async (req, res) => {
  const body = ["GET", "HEAD"].includes(req.method) ? undefined : req;
  const request = new Request("http://localhost" + req.url, {
    method: req.method,
    headers: req.headers,
    body,
    duplex: "half",
  });
  const response = await worker.fetch(request, process.env);
  res.writeHead(response.status, Object.fromEntries(response.headers));
  res.end(new Uint8Array(await response.arrayBuffer()));
}).listen(Number(process.env.PORT || 3000), "127.0.0.1");
