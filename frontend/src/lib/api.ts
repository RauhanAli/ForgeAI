const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("forgeai_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  register: (email: string, password: string, fullName?: string) =>
    request("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name: fullName }),
    }),

  login: async (email: string, password: string) => {
    const data = await request<{ access_token: string }>("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    localStorage.setItem("forgeai_token", data.access_token);
    return data;
  },

  logout: () => localStorage.removeItem("forgeai_token"),

  me: () => request<{ id: number; email: string; full_name: string | null }>("/api/v1/auth/me"),

  listProjects: () =>
    request<
      Array<{
        id: number;
        name: string;
        description: string | null;
        requirements: string;
        chain: string;
        status: string;
        created_at: string;
      }>
    >("/api/v1/projects"),

  createProject: (data: {
    name: string;
    description?: string;
    requirements: string;
    chain: string;
  }) =>
    request("/api/v1/projects", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getProject: (id: number) => request(`/api/v1/projects/${id}`),

  startWorkflow: (projectId: number, autoDeploy = false) =>
    request(`/api/v1/workflows/projects/${projectId}/start`, {
      method: "POST",
      body: JSON.stringify({ auto_deploy: autoDeploy }),
    }),

  getLatestWorkflow: (projectId: number) =>
    request<{
      id: number;
      status: string;
      current_agent: string | null;
      plan: string | null;
      error: string | null;
      tasks: Array<{ id: number; agent_type: string; name: string; status: string }>;
      artifacts: Array<{
        id: number;
        artifact_type: string;
        name: string;
        path: string | null;
        content: string | null;
      }>;
    }>(`/api/v1/workflows/projects/${projectId}/latest`),
};
