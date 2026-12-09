import { defineRailway, github, image, project, service, volume } from "railway/iac";

// Shared secrets are created on Railway, never stored in this repository.
// Apply only to a new, dedicated project after reviewing the plan and cost.
export default defineRailway((ctx) => {
  const appointments = volume("appointments", { region: "europe-west4", sizeMB: 512 });
  const n8nData = volume("n8n-data", { region: "europe-west4", sizeMB: 512 });
  const source = () => github("Hypercan/hastane_otomasyon", { branch: "main" });
  const api = service("api", {
    source: source(),
    start: "python -m mhrs.api",
    healthcheck: "/health",
    replicas: { "europe-west4": 1 },
    env: { PORT: "8000", MHRS_API_PORT: "8000", MHRS_DB_PATH: "/data/appointments.sqlite3" },
    volumeMounts: { "/data": appointments },
  });
  const n8n = service("n8n", {
    source: image("n8nio/n8n:2.42.4"),
    healthcheck: "/healthz",
    replicas: { "europe-west4": 1 },
    env: {
      PORT: "5678", N8N_PORT: "5678", N8N_LISTEN_ADDRESS: "0.0.0.0",
      RAILWAY_RUN_UID: "0", N8N_USER_FOLDER: "/home/node",
      N8N_PROTOCOL: "https", N8N_PROXY_HOPS: "1", GENERIC_TIMEZONE: "Europe/Istanbul",
      TZ: "Europe/Istanbul", N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS: "true",
      N8N_ENCRYPTION_KEY: ctx.shared.N8N_ENCRYPTION_KEY,
      N8N_HOST: "${{RAILWAY_PUBLIC_DOMAIN}}",
      N8N_EDITOR_BASE_URL: "https://${{RAILWAY_PUBLIC_DOMAIN}}",
      WEBHOOK_URL: "https://${{RAILWAY_PUBLIC_DOMAIN}}/",
      EXECUTIONS_DATA_SAVE_ON_SUCCESS: "none", EXECUTIONS_DATA_SAVE_ON_ERROR: "none",
      EXECUTIONS_DATA_PRUNE: "true", EXECUTIONS_DATA_MAX_AGE: "24",
      N8N_DIAGNOSTICS_ENABLED: "false", N8N_PERSONALIZATION_ENABLED: "false",
    },
    volumeMounts: { "/home/node/.n8n": n8nData },
  });
  const web = service("web", {
    source: source(),
    start: "python -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501 --browser.gatherUsageStats=false",
    healthcheck: "/_stcore/health",
    replicas: { "europe-west4": 1 },
    env: {
      PORT: "8501",
      MHRS_COMMAND_URL: "http://api.railway.internal:8000/v1/commands",
      MHRS_CHAT_URL: "http://api.railway.internal:8000/v1/chat",
      MHRS_AI_CHAT_URL: "http://n8n.railway.internal:5678/webhook/mhrs-modul4-gemini",
      MHRS_SHARED_WORKSPACE: ctx.shared.MHRS_SHARED_WORKSPACE,
      MHRS_DEMO_PASSWORD: ctx.shared.MHRS_DEMO_PASSWORD,
      MHRS_N8N_WEBHOOK_TOKEN: ctx.shared.MHRS_N8N_WEBHOOK_TOKEN,
    },
  });
  return project("mhrs-ekip-demo", { resources: [api, n8n, web, appointments, n8nData] });
});
