export default {
  webServer: {
    command: "python -m uvicorn pitwall.api:app --port 8061",
    cwd: "..",
    url: "http://127.0.0.1:8061/api/health",
    timeout: 90000,
  },
  workers: 1,
};
