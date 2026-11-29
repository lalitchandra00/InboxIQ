
const API_BASE_URL = "https://email-classifier-140m.onrender.com";

export async function getEmails() {
  const response = await fetch(`${API_BASE_URL}/emails`);

  if (!response.ok) {
    throw new Error(`Failed to fetch emails: ${response.status}`);
  }

  return response.json();
}

export async function getEmail(emailId) {
  const response = await fetch(`${API_BASE_URL}/emails/${emailId}`);

  if (!response.ok) {
    throw new Error(`Failed to fetch email: ${response.status}`);
  }

  return response.json();
}

export async function classifyEmail(subject, body) {
  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ subject, body }),
  });

  if (!response.ok) {
    throw new Error(`Classification failed: ${response.status}`);
  }

  return response.json();
}

export async function syncEmails() {
  const response = await fetch(`${API_BASE_URL}/emails/sync`, {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error(`Email synchronization failed: ${response.status}`);
  }

  return response.json();
}

export async function updateEmailCategory(emailId, category) {
  const response = await fetch(`${API_BASE_URL}/emails/${emailId}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ category }),
  });

  if (!response.ok) {
    throw new Error(`Category update failed: ${response.status}`);
  }

  return response.json();
}

export async function deleteEmail(emailId) {
  const response = await fetch(`${API_BASE_URL}/emails/${emailId}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    throw new Error(`Email deletion failed: ${response.status}`);
  }

  return response.json();
}
