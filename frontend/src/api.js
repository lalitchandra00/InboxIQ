
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function getAuthUrl() {
  return `${API_BASE_URL}/auth/google`;
}

export async function getAuthStatus() {
  const response = await fetch(`${API_BASE_URL}/auth/status`);
  if (!response.ok) {
    throw new Error("Could not check Gmail connection");
  }
  return response.json();
}

// Fetch all emails
export async function getEmails() {
  const response = await fetch(`${API_BASE_URL}/emails`);

  if (!response.ok) {
    throw new Error("Failed to fetch emails");
  }

  return response.json();
}

// Fetch one email
export async function getEmail(emailId) {
  const response = await fetch(`${API_BASE_URL}/emails/${emailId}`);

  if (!response.ok) {
    throw new Error("Failed to fetch email");
  }

  return response.json();
}

// Classify an email
export async function classifyEmail(subject, body) {
  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ subject, body }),
  });

  if (!response.ok) {
    throw new Error("Classification failed");
  }

  return response.json();
}

// Synchronize Gmail emails
export async function syncEmails() {
  const response = await fetch(`${API_BASE_URL}/emails/sync`, {
    method: "POST",
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Email synchronization failed");
  }

  return response.json();
}

// Update email category
export async function updateEmailCategory(emailId, category) {
  const response = await fetch(`${API_BASE_URL}/emails/${emailId}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ category }),
  });

  if (!response.ok) {
    throw new Error("Category update failed");
  }

  return response.json();
}

// Delete an email
export async function deleteEmail(emailId) {
  const response = await fetch(`${API_BASE_URL}/emails/${emailId}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    throw new Error("Email deletion failed");
  }

  return response.json();
}

async function postJson(path, payload) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    credentials: "include",
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    let detail = "";
    try {
      const data = await response.json();
      detail = data.detail || "";
    } catch {
      detail = "";
    }
    throw new Error(detail || "Request failed");
  }

  return response.json();
}

// Chat with the AI assistant
export async function assistantChat(message, emailId = null, history = []) {
  return postJson("/assistant/chat", {
    message,
    email_id: emailId,
    history,
  });
}

// Summarize one email with AI
export async function summarizeEmailById(emailId) {
  return postJson(`/emails/${emailId}/summary`, {});
}

// Generate an AI email draft
export async function generateEmailDraft(instruction, replyToId = null) {
  return postJson("/assistant/draft", {
    instruction,
    reply_to_id: replyToId,
  });
}

// Send an email through Gmail
export async function sendEmailRequest(payload) {
  return postJson("/emails/send", payload);
}

// Save an email as a Gmail draft
export async function saveDraftRequest(payload) {
  return postJson("/emails/draft", payload);
}
