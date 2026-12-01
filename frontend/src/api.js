
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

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
