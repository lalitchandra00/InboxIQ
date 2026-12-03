
import { useEffect, useMemo, useState } from "react";
import {
  getEmails,
  syncEmails,
  deleteEmail,
  assistantChat,
  summarizeEmailById,
  generateEmailDraft,
  sendEmailRequest,
  saveDraftRequest,
  getAuthUrl,
  getAuthStatus,
} from "./api";
import {
  Search, Plus, Inbox, Send, FileText, Archive, Trash2, Star,
  Settings, HelpCircle, Moon, Sun, Bell, ChevronDown, ChevronLeft,
  ChevronRight, MoreHorizontal, Paperclip, Reply, Forward, Sparkles,
  Bot, SendHorizontal, RefreshCw, Filter, Mail, Briefcase,
  GraduationCap, Users, ShieldCheck, Tag, X, Check, CheckCheck,
  ArrowDownUp, RotateCcw, Save, Smartphone, Monitor, Trash,
} from "lucide-react";
import "./App.css";

const initialEmails = [
  {
    id: 1, sender: "Google Careers", email: "careers@google.com",
    subject: "Your application update - Software Engineering Intern",
    preview: "Thank you for applying. We are pleased to inform you that your application has moved to the next stage...",
    body: "Hello,\n\nThank you for applying for the Software Engineering Internship at Google.\n\nWe are pleased to inform you that your application has moved to the next stage of our recruitment process. Our recruiting team will contact you with further details soon.\n\nBest regards,\nGoogle Careers Team",
    time: "10:42 AM", date: "2026-11-29T10:42:00",
    category: "Job/Internship", unread: true, starred: true,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#4285F4", initials: "G", attachments: [],
  },
  {
    id: 2, sender: "Microsoft", email: "careers@microsoft.com",
    subject: "Microsoft Imagine Cup 2026 - Registration Open",
    preview: "Join thousands of students around the world and showcase your innovation...",
    body: "Hello Student,\n\nRegistration for Microsoft Imagine Cup 2026 is now open!\n\nJoin students from around the world and showcase your innovation. Build something amazing, collaborate with others, and get a chance to present your ideas.\n\nRegister today!\n\nMicrosoft Team",
    time: "9:18 AM", date: "2026-11-29T09:18:00",
    category: "Education", unread: true, starred: false,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#00A4EF", initials: "M", attachments: ["ImagineCup_Guidelines.pdf"],
  },
  {
    id: 3, sender: "LinkedIn", email: "notifications@linkedin.com",
    subject: "You appeared in 48 searches this week",
    preview: "Your profile is getting noticed! See who is discovering your profile...",
    body: "Hi there,\n\nYour LinkedIn profile appeared in 48 searches this week.\n\nKeep your profile updated and continue connecting with professionals in your field to increase your visibility.\n\nThe LinkedIn Team",
    time: "Yesterday", date: "2026-11-28T10:00:00",
    category: "Social", unread: false, starred: false,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#0A66C2", initials: "in", attachments: [],
  },
  {
    id: 4, sender: "College Administration", email: "admin@college.edu",
    subject: "Important: Semester Examination Schedule",
    preview: "Please find attached the updated examination timetable for the upcoming semester...",
    body: "Dear Students,\n\nPlease find attached the updated examination timetable for the upcoming semester.\n\nMake sure to check your respective subjects, dates, and examination timings carefully.\n\nFor any queries, contact the examination department.\n\nRegards,\nCollege Administration",
    time: "Yesterday", date: "2026-11-28T08:30:00",
    category: "Education", unread: true, starred: false,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#8B5CF6", initials: "CA", attachments: ["Exam_Timetable.pdf"],
  },
  {
    id: 5, sender: "Instagram", email: "no-reply@mail.instagram.com",
    subject: "New login to your account",
    preview: "We noticed a new login to your Instagram account from a device...",
    body: "Hello,\n\nWe noticed a new login to your Instagram account.\n\nIf this was you, you can safely ignore this message. If you don't recognize this activity, please secure your account immediately.\n\nInstagram Security Team",
    time: "Mon", date: "2026-11-24T09:00:00",
    category: "Authentication", unread: false, starred: false,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#E1306C", initials: "IG", attachments: [],
  },
  {
    id: 6, sender: "Netflix", email: "info@netflix.com",
    subject: "What's new on Netflix this week",
    preview: "Discover the latest movies and shows selected just for you...",
    body: "Hello!\n\nHere are some of the latest movies and shows available on Netflix this week.\n\nOpen Netflix to explore the latest releases and find something to watch.\n\nEnjoy your viewing!\nNetflix Team",
    time: "Sun", date: "2026-11-23T09:00:00",
    category: "Others", unread: false, starred: false,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#E50914", initials: "N", attachments: [],
  },
  {
    id: 7, sender: "Amazon", email: "shipment-tracking@amazon.com",
    subject: "Your order has been shipped!",
    preview: "Great news! Your order is on its way. Track your package...",
    body: "Hello,\n\nGreat news! Your order has been shipped.\n\nYou can track your package using the tracking information in your Amazon account.\n\nThank you for shopping with us!\nAmazon Team",
    time: "Sat", date: "2026-11-22T09:00:00",
    category: "Others", unread: false, starred: true,
    archived: false, trashed: false, sent: false, draft: false,
    color: "#FF9900", initials: "a", attachments: [],
  },
];

const categories = [
  { name: "All Mail", icon: Inbox },
  { name: "Job/Internship", icon: Briefcase },
  { name: "Education", icon: GraduationCap },
  { name: "Social", icon: Users },
  { name: "Authentication", icon: ShieldCheck },
  { name: "Others", icon: Tag },
];

const readStored = (key, fallback) => {
  try {
    const value = localStorage.getItem(key);
    return value ? JSON.parse(value) : fallback;
  } catch {
    return fallback;
  }
};


function formatEmail(email) {
  const sender = email.sender || "Unknown Sender";
  const body = email.body || "";
  const direction = email.direction || "received";

  const initials = sender
    .split(/[ @.]+/)
    .filter(Boolean)
    .slice(0, 2)
    .map(part => part[0].toUpperCase())
    .join("");

  return {
    id: email.id,
    gmailMessageId: email.gmail_message_id,
    sender: sender,
    email: sender,
    recipient: email.recipient || "",
    direction: direction,
    subject: email.subject || "(No subject)",
    preview: body.replace(/\s+/g, " ").slice(0, 110),
    body: body,
    time: email.received_at
      ? new Date(email.received_at).toLocaleString()
      : "",
    category: email.category || "Others",

    unread: false,
    starred: false,
    archived: false,
    trashed: false,
    sent: direction === "sent",
    draft: direction === "draft",
    color: "#64748b",
    initials: initials || "?",
    attachments: []
  };
}

function App() {
  const [emails, setEmails] = useState([]);
  const [drafts, setDrafts] = useState(() => readStored("inboxiq-drafts", []));
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedIds, setSelectedIds] = useState([]);
  const [activeCategory, setActiveCategory] = useState("All Mail");
  const [activeEmailTab, setActiveEmailTab] = useState("All");
  const [activeNav, setActiveNav] = useState("Inbox");
  const [search, setSearch] = useState("");
  const [sortOrder, setSortOrder] = useState("newest");
  const [darkMode, setDarkMode] = useState(() => readStored("inboxiq-theme", true));
  const [showAssistant, setShowAssistant] = useState(true);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [mobileView, setMobileView] = useState("list");
  const [chatInput, setChatInput] = useState("");
  const [chatMessages, setChatMessages] = useState([{
    sender: "ai",
    text: "Hi! I'm your InboxIQ assistant. I can help you understand, organize, and manage your emails. What would you like to do?",
  }]);
  const [chatLoading, setChatLoading] = useState(false);
  const [notice, setNotice] = useState("");
  const [gmailStatus, setGmailStatus] = useState(null);
  const [gmailAccount, setGmailAccount] = useState("");

  const [composeOpen, setComposeOpen] = useState(false);
  const [composeMode, setComposeMode] = useState("new");
  const [composeReplyToId, setComposeReplyToId] = useState(null);
  const [editingDraftId, setEditingDraftId] = useState(null);
  const [recipient, setRecipient] = useState("");
  const [composeSubject, setComposeSubject] = useState("");
  const [composeBody, setComposeBody] = useState("");
  const [composeError, setComposeError] = useState("");
  const [aiInstruction, setAiInstruction] = useState("");
  const [aiDrafting, setAiDrafting] = useState(false);

  useEffect(() => {
    loadEmails();

    getAuthStatus()
      .then((status) => {
        setGmailStatus(Boolean(status?.connected));
        setGmailAccount(status?.email || "");
      })
      .catch(() => setGmailStatus(null));

    const params = new URLSearchParams(window.location.search);
    const gmail = params.get("gmail");

    if (gmail === "connected") {
      setNotice("Gmail connected. Syncing your inbox...");
      (async () => {
        try {
          await syncEmails();
          await loadEmails();
          const status = await getAuthStatus();
          setGmailStatus(Boolean(status?.connected));
          setGmailAccount(status?.email || "");
        } catch (error) {
          setError(error.message);
        }
      })();
    } else if (gmail === "error") {
      setNotice(`Gmail connection failed: ${params.get("reason") || "unknown error"}`);
    }

    if (gmail) {
      params.delete("gmail");
      params.delete("reason");
      const query = params.toString();
      window.history.replaceState(
        {},
        "",
        `${window.location.pathname}${query ? `?${query}` : ""}`
      );
    }
  }, []);

  async function loadEmails() {
    try {
      setLoading(true);
      setError("");

      const data = await getEmails();
      const formattedEmails = data.map(formatEmail);

      setEmails(formattedEmails);
      setSelectedEmail(previous => (
        formattedEmails.find(item => item.id === previous?.id) ||
        formattedEmails[0] ||
        null
      ));

      const serverDrafts = formattedEmails
        .filter(item => item.draft)
        .map(item => ({
          id: item.id,
          server: true,
          recipient: item.recipient,
          subject: item.subject === "(No subject)" ? "" : item.subject,
          body: item.body,
          updatedAt: item.time,
        }));

      setDrafts(previous => [
        ...serverDrafts,
        ...previous.filter(item => !item.server),
      ]);
    } catch (error) {
      console.error(error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  }

  const connectGmail = () => {
    window.location.href = getAuthUrl();
  };

  useEffect(() => {
    localStorage.setItem("inboxiq-emails", JSON.stringify(emails));
  }, [emails]);

  useEffect(() => {
    localStorage.setItem("inboxiq-drafts", JSON.stringify(drafts));
  }, [drafts]);

  useEffect(() => {
    localStorage.setItem("inboxiq-theme", JSON.stringify(darkMode));
  }, [darkMode]);

  useEffect(() => {
    if (!notice) return;
    const timer = window.setTimeout(() => setNotice(""), 3500);
    return () => window.clearTimeout(timer);
  }, [notice]);

  const inboxEmails = emails.filter(
    (email) => !email.archived && !email.trashed && !email.sent && !email.draft
  );

  const unreadCount = inboxEmails.filter((email) => email.unread).length;
  const archiveCount = emails.filter((email) => email.archived && !email.trashed).length;
  const trashCount = emails.filter((email) => email.trashed).length;

  const filteredEmails = useMemo(() => {
    const query = search.trim().toLowerCase();

    let result = emails.filter((email) => {
      const matchesSearch = [
        email.sender, email.email, email.subject, email.preview, email.body,
      ].some((value) => (value || "").toLowerCase().includes(query));

      const matchesTab =
        activeEmailTab === "All" ||
        (activeEmailTab === "Unread" && email.unread) ||
        (activeEmailTab === "Read" && !email.unread);

      let matchesNav = false;
      if (activeNav === "Inbox") {
        matchesNav = !email.archived && !email.trashed && !email.sent && !email.draft;
      } else if (activeNav === "Starred") {
        matchesNav = email.starred && !email.archived && !email.trashed && !email.sent && !email.draft;
      } else if (activeNav === "Sent") {
        matchesNav = email.sent && !email.trashed;
      } else if (activeNav === "Archive") {
        matchesNav = email.archived && !email.trashed;
      } else if (activeNav === "Trash") {
        matchesNav = email.trashed;
      }

      const matchesCategory =
        activeCategory === "All Mail" || email.category === activeCategory;

      return matchesSearch && matchesTab && matchesNav &&
        (activeNav === "Inbox" || activeNav === "Starred" ? matchesCategory : true);
    });

    result.sort((a, b) => {
      const dateA = new Date(a.date || 0).getTime();
      const dateB = new Date(b.date || 0).getTime();
      return sortOrder === "newest" ? dateB - dateA : dateA - dateB;
    });

    return result;
  }, [emails, search, activeEmailTab, activeNav, activeCategory, sortOrder]);

  const updateEmail = (id, updates) => {
    setEmails((previous) =>
      previous.map((email) => email.id === id ? { ...email, ...updates } : email)
    );
    setSelectedEmail((previous) =>
      previous?.id === id ? { ...previous, ...updates } : previous
    );
  };

  const selectEmail = (email) => {
    setSelectedEmail(email);
    setMobileView("message");
    if (email.unread) updateEmail(email.id, { unread: false });
  };

  const toggleStar = (email) => updateEmail(email.id, { starred: !email.starred });

  const markRead = (email, unread) => {
    updateEmail(email.id, { unread });
    setNotice(unread ? "Email marked as unread." : "Email marked as read.");
  };

  const handleCategory = (category) => {
    setActiveCategory(category);
    setActiveNav("Inbox");
    setActiveEmailTab("All");
    setSelectedIds([]);
    const first = emails.find((email) =>
      !email.archived && !email.trashed && !email.sent && !email.draft &&
      (category === "All Mail" || email.category === category)
    );
    setSelectedEmail(first || null);
    setMobileView("list");
  };

  const handleNavigation = (nav) => {
    setActiveNav(nav);
    setActiveCategory("All Mail");
    setActiveEmailTab("All");
    setSelectedIds([]);
    setMobileView("list");

    if (nav === "Drafts") {
      setSelectedEmail(null);
      return;
    }

    const first = emails.find((email) => {
      if (nav === "Inbox") return !email.archived && !email.trashed && !email.sent && !email.draft;
      if (nav === "Starred") return email.starred && !email.archived && !email.trashed && !email.sent && !email.draft;
      if (nav === "Sent") return email.sent && !email.trashed;
      if (nav === "Archive") return email.archived && !email.trashed;
      if (nav === "Trash") return email.trashed;
      return false;
    });
    setSelectedEmail(first || null);
  };

  const toggleSelected = (id) => {
    setSelectedIds((previous) =>
      previous.includes(id) ? previous.filter((item) => item !== id) : [...previous, id]
    );
  };

  const selectAllVisible = () => {
    const visibleIds = filteredEmails.map((email) => email.id);
    const allSelected = visibleIds.length > 0 && visibleIds.every((id) => selectedIds.includes(id));
    setSelectedIds((previous) =>
      allSelected
        ? previous.filter((id) => !visibleIds.includes(id))
        : [...new Set([...previous, ...visibleIds])]
    );
  };

  const bulkUpdate = (updates, message) => {
    if (!selectedIds.length) return;
    setEmails((previous) =>
      previous.map((email) => selectedIds.includes(email.id) ? { ...email, ...updates } : email)
    );
    if (selectedEmail && selectedIds.includes(selectedEmail.id)) {
      setSelectedEmail((previous) => previous ? { ...previous, ...updates } : null);
    }
    setSelectedIds([]);
    setNotice(message);
  };

  const handleDelete = async () => {
    if (!selectedEmail) return;

    try {
      await deleteEmail(selectedEmail.id);

      const updatedEmails = emails.filter(
        (email) => email.id !== selectedEmail.id
      );

      setEmails(updatedEmails);
      setSelectedEmail(updatedEmails[0] || null);
    } catch (error) {
      console.error("Delete failed:", error);
      setError(error.message);
    }
  };

  const handleArchive = () => {
    if (selectedIds.length) {
      bulkUpdate({ archived: true, trashed: false }, `${selectedIds.length} email(s) archived.`);
      return;
    }
    if (!selectedEmail) return;
    updateEmail(selectedEmail.id, { archived: true, trashed: false });
    setSelectedEmail(null);
    setNotice("Email archived.");
  };

  const handleRestore = () => {
    if (!selectedEmail) return;
    updateEmail(selectedEmail.id, { archived: false, trashed: false, sent: false });
    setSelectedEmail(null);
    setActiveNav("Inbox");
    setActiveCategory("All Mail");
    setNotice("Email restored to Inbox.");
  };

  const handlePermanentDelete = () => {
    if (!selectedEmail?.trashed) return;
    setEmails((previous) => previous.filter((email) => email.id !== selectedEmail.id));
    setSelectedEmail(null);
    setNotice("Email permanently deleted from this browser.");
  };

  const handleRefresh = async () => {
    try {
      await syncEmails();
      await loadEmails();
    } catch (error) {
      console.error("Refresh failed:", error);
      setError(error.message);
    }
  };

  const openCompose = (mode = "new", draft = null) => {
    setComposeMode(mode);
    setComposeError("");
    setAiInstruction("");
    setAiDrafting(false);
    setEditingDraftId(draft?.id ?? null);
    setComposeReplyToId(
      draft ? (draft.server ? draft.id : null) :
      mode === "reply" && selectedEmail ? selectedEmail.id : null
    );

    if (draft) {
      setRecipient(draft.recipient || "");
      setComposeSubject(draft.subject || "");
      setComposeBody(draft.body || "");
    } else if (mode === "reply" && selectedEmail) {
      setRecipient(selectedEmail.sent ? selectedEmail.recipient || "" : selectedEmail.email);
      setComposeSubject(
        selectedEmail.subject.toLowerCase().startsWith("re:")
          ? selectedEmail.subject : `Re: ${selectedEmail.subject}`
      );
      setComposeBody(
        `\n\n---------- Original Message ----------\nFrom: ${selectedEmail.sender} <${selectedEmail.email}>\nSubject: ${selectedEmail.subject}\n\n${selectedEmail.body}`
      );
    } else if (mode === "forward" && selectedEmail) {
      setRecipient("");
      setComposeSubject(
        selectedEmail.subject.toLowerCase().startsWith("fwd:")
          ? selectedEmail.subject : `Fwd: ${selectedEmail.subject}`
      );
      setComposeBody(
        `\n\n---------- Forwarded Message ----------\nFrom: ${selectedEmail.sender} <${selectedEmail.email}>\nSubject: ${selectedEmail.subject}\nDate: ${selectedEmail.time}\n\n${selectedEmail.body}`
      );
    } else {
      setRecipient("");
      setComposeSubject("");
      setComposeBody("");
    }
    setComposeOpen(true);
  };

  const closeCompose = () => {
    setComposeOpen(false);
    setComposeError("");
    setAiInstruction("");
    setAiDrafting(false);
  };

  const saveDraft = async () => {
    if (aiDrafting) return;

    try {
      await saveDraftRequest({
        to: recipient.trim(),
        subject: composeSubject.trim(),
        body: composeBody,
        reply_to_id: composeReplyToId,
      });

      setComposeOpen(false);
      setEditingDraftId(null);
      setRecipient("");
      setComposeSubject("");
      setComposeBody("");
      setComposeReplyToId(null);
      setNotice("Draft saved to Gmail.");
      await loadEmails();
      return;
    } catch (error) {
      console.error("Draft save failed:", error);
    }

    const draft = {
      id: editingDraftId || Date.now(),
      recipient: recipient.trim(),
      subject: composeSubject.trim(),
      body: composeBody,
      updatedAt: new Date().toISOString(),
    };

    setDrafts((previous) => {
      const exists = previous.some((item) => item.id === draft.id);
      return exists
        ? previous.map((item) => item.id === draft.id ? draft : item)
        : [draft, ...previous];
    });

    setComposeOpen(false);
    setEditingDraftId(null);
    setRecipient("");
    setComposeSubject("");
    setComposeBody("");
    setComposeReplyToId(null);
    setNotice("Gmail unavailable - draft saved in this browser.");
  };

  const deleteDraft = async (id) => {
    const target = drafts.find((draft) => draft.id === id);

    if (target?.server) {
      try {
        await deleteEmail(id);
        await loadEmails();
        setNotice("Draft deleted.");
      } catch (error) {
        setNotice(`Could not delete draft: ${error.message}`);
      }
      return;
    }

    setDrafts((previous) => previous.filter((draft) => draft.id !== id));
    setNotice("Draft deleted.");
  };

  const handleAiDraft = async () => {
    const instruction = aiInstruction.trim();

    if (!instruction || aiDrafting) return;

    setAiDrafting(true);
    setComposeError("");

    try {
      const draft = await generateEmailDraft(instruction, composeReplyToId);

      if (draft.to) setRecipient(draft.to);
      if (draft.subject) setComposeSubject(draft.subject);
      if (draft.body) setComposeBody(draft.body);
      setNotice("AI draft generated. Review before sending.");
    } catch (error) {
      setComposeError(error.message);
    } finally {
      setAiDrafting(false);
    }
  };

  const handleComposeSend = async (event) => {
    event.preventDefault();
    const cleanRecipient = recipient.trim();
    const cleanSubject = composeSubject.trim();
    const cleanBody = composeBody.trim();

    if (!cleanRecipient || !cleanSubject || !cleanBody) {
      setComposeError("Please fill in the recipient, subject, and message.");
      return;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleanRecipient)) {
      setComposeError("Please enter a valid recipient email address.");
      return;
    }

    setComposeError("");
    setNotice("");

    try {
      await sendEmailRequest({
        to: cleanRecipient,
        subject: cleanSubject,
        body: cleanBody,
        reply_to_id: composeReplyToId,
      });
    } catch (error) {
      setComposeError(error.message);
      return;
    }

    if (editingDraftId) await deleteDraft(editingDraftId);

    setComposeOpen(false);
    setEditingDraftId(null);
    setRecipient("");
    setComposeSubject("");
    setComposeBody("");
    setComposeReplyToId(null);
    setActiveNav("Sent");
    setActiveCategory("All Mail");
    setSelectedIds([]);
    setMobileView("list");
    setNotice(
      composeMode === "reply" ? "Reply sent via Gmail." :
      composeMode === "forward" ? "Forward sent via Gmail." :
      "Message sent via Gmail."
    );

    await loadEmails();
  };

  const handleSendMessage = async () => {
    if (!chatInput.trim() || chatLoading) return;

    const userMessage = chatInput.trim();
    const history = chatMessages
      .slice(-8)
      .map((message) => ({
        role: message.sender === "ai" ? "assistant" : "user",
        content: message.text,
      }));

    setChatMessages((previous) => [...previous, { sender: "user", text: userMessage }]);
    setChatInput("");
    setChatLoading(true);

    try {
      const result = await assistantChat(
        userMessage,
        selectedEmail?.id ?? null,
        history
      );

      setChatMessages((previous) => [
        ...previous,
        { sender: "ai", text: result.reply || "Done." },
      ]);

      if (result.refresh) {
        await loadEmails();
      }
    } catch (error) {
      setChatMessages((previous) => [
        ...previous,
        { sender: "ai", text: `Sorry, something went wrong: ${error.message}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const summarizeEmail = async () => {
    if (!selectedEmail || chatLoading) return;

    setShowAssistant(true);
    setChatMessages((previous) => [
      ...previous,
      { sender: "user", text: `Summarize this email: ${selectedEmail.subject}` },
    ]);
    setChatLoading(true);

    try {
      const result = await summarizeEmailById(selectedEmail.id);
      setChatMessages((previous) => [
        ...previous,
        { sender: "ai", text: result.summary },
      ]);
    } catch (error) {
      setChatMessages((previous) => [
        ...previous,
        { sender: "ai", text: `Could not summarize this email: ${error.message}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const composeTitle = composeMode === "reply" ? "Reply to Email" :
    composeMode === "forward" ? "Forward Email" :
    editingDraftId ? "Edit Draft" : "New Message";

  const navItems = [
    { name: "Inbox", icon: Inbox },
    { name: "Starred", icon: Star },
    { name: "Sent", icon: Send },
    { name: "Drafts", icon: FileText },
    { name: "Archive", icon: Archive },
    { name: "Trash", icon: Trash2 },
  ];

  const notificationItems = [
    ...(unreadCount ? [`You have ${unreadCount} unread email(s).`] : []),
    ...(drafts.length ? [`You have ${drafts.length} saved draft(s).`] : []),
    "Your AI assistant is ready to help.",
  ];

  return (
    <div className={`app ${darkMode ? "dark-theme" : "light-theme"}`}>
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon"><Mail size={23} /></div>
          <span>Inbox<span className="brand-highlight">IQ</span></span>
        </div>

        <div className="top-search">
          <Search size={19} />
          <input
            placeholder="Search sender, subject, or message..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
          {search && <button className="icon-button" onClick={() => setSearch("")}><X size={15} /></button>}
          <span className="search-shortcut">Search</span>
        </div>

        <div className="top-actions">
          <button className="icon-button" onClick={() => setDarkMode(!darkMode)} title="Toggle theme">
            {darkMode ? <Sun size={20} /> : <Moon size={20} />}
          </button>
          <div className="notification-wrap">
            <button className="notification icon-button" onClick={() => setShowNotifications(!showNotifications)} title="Notifications">
              <Bell size={21} />
              {(unreadCount + drafts.length) > 0 && <span className="notification-count">{unreadCount + drafts.length}</span>}
            </button>
            {showNotifications && (
              <div className="notification-panel">
                <div className="panel-title"><strong>Notifications</strong><button className="icon-button" onClick={() => setShowNotifications(false)}><X size={16} /></button></div>
                {notificationItems.map((item, index) => <p className="notification-item" key={index}>{item}</p>)}
              </div>
            )}
          </div>
        </div>
      </header>

      {(error || gmailStatus === false) && (
        <div className="connection-banner">
          <span>
            {error
              ? `Could not load emails: ${error}`
              : "Gmail is not connected. Connect it to sync your inbox."}
          </span>
          <div>
            <button className="secondary-button" onClick={connectGmail}>Connect Gmail</button>
            <button className="secondary-button" onClick={() => { setError(""); loadEmails(); }}>Retry</button>
          </div>
        </div>
      )}

      <div className={`workspace ${mobileView === "message" ? "mobile-message-view" : ""}`}>
        <aside className="sidebar">
          <button className="compose-button" onClick={() => openCompose("new")}><Plus size={19} /> Compose</button>

          <div className="sidebar-section">
            <p className="sidebar-heading">MAILBOX</p>
            {navItems.map(({ name, icon: Icon }) => (
              <button key={name} className={`nav-item ${activeNav === name ? "active" : ""}`} onClick={() => handleNavigation(name)}>
                <Icon size={18} /><span>{name}</span>
                {name === "Inbox" && unreadCount > 0 && <span className="nav-count">{unreadCount}</span>}
                {name === "Drafts" && drafts.length > 0 && <span className="nav-count">{drafts.length}</span>}
                {name === "Archive" && archiveCount > 0 && <span className="nav-count">{archiveCount}</span>}
                {name === "Trash" && trashCount > 0 && <span className="nav-count">{trashCount}</span>}
              </button>
            ))}
          </div>

          <div className="sidebar-section categories-section">
            <p className="sidebar-heading">SMART CATEGORIES</p>
            {categories.map(({ name, icon: Icon }) => {
              const count = inboxEmails.filter((email) => name === "All Mail" || email.category === name).length;
              return (
                <button key={name} className={`nav-item category-item ${activeCategory === name && activeNav === "Inbox" ? "active" : ""}`} onClick={() => handleCategory(name)}>
                  <Icon size={18} /><span>{name}</span><span className="nav-count">{count}</span>
                </button>
              );
            })}
          </div>

          <div className="sidebar-bottom">
            <button className="nav-item" onClick={() => setShowSettings(true)}><Settings size={18} /><span>Settings</span></button>
            <button className="nav-item" onClick={() => setNotice("Help and support will be available in a future version.")}><HelpCircle size={18} /><span>Help & Support</span></button>
            <div className="storage-card">
              <div className="storage-title"><span>Storage</span><span>65%</span></div>
              <div className="storage-bar"><div className="storage-progress" /></div>
              <p>6.5 GB of 10 GB used</p>
            </div>
          </div>
        </aside>

        <section className="email-list">
          <div className="list-header">
            <div>
              <h2>{activeNav === "Inbox" && activeCategory !== "All Mail" ? activeCategory : activeNav}</h2>
              <p>{activeNav === "Drafts" ? `${drafts.length} drafts` : `${filteredEmails.length} messages`}</p>
            </div>
            <div className="list-actions">
              <button className="icon-button" title="Refresh" onClick={handleRefresh}><RefreshCw size={17} /></button>
              <button className="icon-button" title="Sort order" onClick={() => setSortOrder(sortOrder === "newest" ? "oldest" : "newest")}><ArrowDownUp size={17} /></button>
            </div>
          </div>

          {activeNav === "Drafts" ? (
            <div className="draft-list">
              {drafts.length === 0 ? (
                <div className="empty-list"><FileText size={30} /><p>No saved drafts</p></div>
              ) : drafts.map((draft) => (
                <div className="draft-item" key={draft.id}>
                  <button className="draft-open" onClick={() => openCompose("new", draft)}>
                    <FileText size={19} />
                    <span><strong>{draft.subject || "(No subject)"}</strong><small>{draft.recipient || "No recipient"} · {(draft.body || "").slice(0, 65) || "Empty draft"}</small></span>
                  </button>
                  <button className="icon-button danger-button" title="Delete draft" onClick={() => deleteDraft(draft.id)}><Trash2 size={16} /></button>
                </div>
              ))}
            </div>
          ) : (
            <>
              <div className="email-tabs">
                {["All", "Unread", "Read"].map((tab) => (
                  <button key={tab} className={`email-tab ${activeEmailTab === tab ? "active" : ""}`} onClick={() => setActiveEmailTab(tab)}>{tab}</button>
                ))}
                <span className="sort-label">{sortOrder === "newest" ? "Newest first" : "Oldest first"}</span>
              </div>

              {filteredEmails.length > 0 && (
                <div className="bulk-toolbar">
                  <label className="select-all-label">
                    <input type="checkbox" checked={filteredEmails.length > 0 && filteredEmails.every((email) => selectedIds.includes(email.id))} onChange={selectAllVisible} />
                    <span>Select all</span>
                  </label>
                  {selectedIds.length > 0 && (
                    <div className="bulk-actions">
                      <span>{selectedIds.length} selected</span>
                      <button title="Mark read" onClick={() => bulkUpdate({ unread: false }, "Selected emails marked as read.")}><CheckCheck size={16} /></button>
                      <button title="Mark unread" onClick={() => bulkUpdate({ unread: true }, "Selected emails marked as unread.")}><Mail size={16} /></button>
                      <button title="Archive" onClick={() => bulkUpdate({ archived: true, trashed: false }, "Selected emails archived.")}><Archive size={16} /></button>
                      <button title="Move to Trash" onClick={() => bulkUpdate({ trashed: true, archived: false }, "Selected emails moved to Trash.")}><Trash2 size={16} /></button>
                      <button title="Clear selection" onClick={() => setSelectedIds([])}><X size={16} /></button>
                    </div>
                  )}
                </div>
              )}

              <div className="email-items">
                {filteredEmails.length === 0 ? (
                  <div className="empty-list"><Mail size={30} /><p>No emails found</p></div>
                ) : filteredEmails.map((email) => (
                  <div key={email.id} className={`email-item ${selectedEmail?.id === email.id ? "selected" : ""} ${email.unread ? "unread" : ""}`} onClick={() => selectEmail(email)}>
                    <input className="email-select" type="checkbox" checked={selectedIds.includes(email.id)} onClick={(event) => event.stopPropagation()} onChange={() => toggleSelected(email.id)} aria-label={`Select ${email.subject}`} />
                    <div className="sender-avatar" style={{ backgroundColor: email.color }}>{email.initials}</div>
                    <div className="email-item-content">
                      <div className="email-item-top"><span className="sender-name">{email.sender}</span><span className="email-time">{email.time}</span></div>
                      <p className="email-subject">{email.subject}</p>
                      <p className="email-preview">{email.preview}</p>
                      <div className="email-item-bottom">
                        <span className={`category-label ${email.category.toLowerCase().replace("/", "-")}`}>{email.category}</span>
                        {email.attachments?.length > 0 && <span className="attachment-indicator"><Paperclip size={13} />{email.attachments.length}</span>}
                      </div>
                    </div>
                    <div className="email-item-controls">
                      <button className={`star-button ${email.starred ? "starred" : ""}`} title="Star email" onClick={(event) => { event.stopPropagation(); toggleStar(email); }}><Star size={16} fill={email.starred ? "currentColor" : "none"} /></button>
                      <button className="star-button read-toggle" title={email.unread ? "Mark as read" : "Mark as unread"} onClick={(event) => { event.stopPropagation(); markRead(email, !email.unread); }}>{email.unread ? <Check size={15} /> : <Mail size={15} />}</button>
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}
        </section>

        <main className="email-viewer">
          <div className="mobile-back-row">
            <button className="secondary-button" onClick={() => setMobileView("list")}><ChevronLeft size={17} /> Back to emails</button>
          </div>
          {selectedEmail && activeNav !== "Drafts" ? (
            <>
              <div className="viewer-toolbar">
                <div className="viewer-toolbar-left">
                  <button className="icon-button" title="Back to list" onClick={() => setMobileView("list")}><ChevronLeft size={19} /></button>
                  <button className="icon-button" title={selectedEmail.unread ? "Mark as read" : "Mark as unread"} onClick={() => markRead(selectedEmail, !selectedEmail.unread)}>{selectedEmail.unread ? <CheckCheck size={18} /> : <Mail size={18} />}</button>
                  {selectedEmail.trashed ? (
                    <>
                      <button className="icon-button" title="Restore to Inbox" onClick={handleRestore}><RotateCcw size={18} /></button>
                      <button className="icon-button" title="Delete permanently" onClick={handlePermanentDelete}><Trash size={18} /></button>
                    </>
                  ) : selectedEmail.archived ? (
                    <>
                      <button className="icon-button" title="Restore to Inbox" onClick={handleRestore}><Inbox size={18} /></button>
                      <button className="icon-button" title="Move to Trash" onClick={handleDelete}><Trash2 size={18} /></button>
                    </>
                  ) : (
                    <>
                      <button className="icon-button" title="Move to Trash" onClick={handleDelete}><Trash2 size={18} /></button>
                      <button className="icon-button" title="Archive" onClick={handleArchive}><Archive size={18} /></button>
                    </>
                  )}
                </div>
                <div className="viewer-toolbar-right">
                  <button className="icon-button" title="More options" onClick={() => markRead(selectedEmail, !selectedEmail.unread)}><MoreHorizontal size={19} /></button>
                </div>
              </div>

              <div className="message-content">
                <div className="message-category">
                  <span className={`category-label ${selectedEmail.category.toLowerCase().replace("/", "-")}`}>{selectedEmail.category}</span>
                  {selectedEmail.unread && <span className="unread-indicator">Unread</span>}
                  {selectedEmail.archived && <span className="unread-indicator">Archived</span>}
                  {selectedEmail.trashed && <span className="unread-indicator">In Trash</span>}
                  {selectedEmail.sent && <span className="unread-indicator">Sent</span>}
                </div>
                <h1 className="message-subject">{selectedEmail.subject}</h1>
                <div className="message-sender">
                  <div className="sender-avatar large" style={{ backgroundColor: selectedEmail.color }}>{selectedEmail.initials}</div>
                  <div className="sender-details">
                    <strong>{selectedEmail.sender}</strong>
                    <span>{selectedEmail.sent ? `To: ${selectedEmail.recipient}` : selectedEmail.email}</span>
                  </div>
                  <span className="message-time">{selectedEmail.time}</span>
                </div>
                <div className="message-body">{selectedEmail.body.split("\n").map((line, index) => <p key={index}>{line || "\u00A0"}</p>)}</div>

                {selectedEmail.attachments?.length > 0 && (
                  <div className="attachments">
                    <h4><Paperclip size={15} /> Attachments ({selectedEmail.attachments.length})</h4>
                    {selectedEmail.attachments.map((file) => (
                      <div className="attachment-file" key={file}><div className="file-icon"><FileText size={20} /></div><span>{file}</span><button className="icon-button" title="Download unavailable in demo"><ChevronDown size={17} /></button></div>
                    ))}
                  </div>
                )}

                {!selectedEmail.trashed && !selectedEmail.draft && (
                  <div className="message-actions">
                    {!selectedEmail.sent && <button className="secondary-button" onClick={() => openCompose("reply")}><Reply size={16} /> Reply</button>}
                    <button className="secondary-button" onClick={() => openCompose("forward")}><Forward size={16} /> Forward</button>
                    <button className="ai-action-button" onClick={summarizeEmail}><Sparkles size={16} /> Summarize with AI</button>
                  </div>
                )}
              </div>
            </>
          ) : (
            <div className="empty-viewer"><Mail size={45} /><h2>{activeNav === "Drafts" ? "Your saved drafts" : "No email selected"}</h2><p>{activeNav === "Drafts" ? "Select a draft to continue writing." : "Select an email from your inbox to read it here."}</p></div>
          )}
        </main>

        {showAssistant && (
          <aside className="assistant-panel">
            <div className="assistant-header">
              <div className="assistant-heading"><div className="assistant-icon"><Sparkles size={19} /></div><div><h3>AI Assistant</h3><p><span className="online-dot" />Ready to help</p></div></div>
              <button className="icon-button" title="Close assistant" onClick={() => setShowAssistant(false)}><X size={18} /></button>
            </div>
            <div className="assistant-intro"><div className="assistant-welcome-icon"><Bot size={26} /></div><h3>Your personal email assistant</h3><p>Ask me to summarize emails, find important messages, or organize your inbox.</p></div>
            <div className="suggestion-section">
              <p className="suggestion-heading">SUGGESTED PROMPTS</p>
              <button className="suggestion-card" onClick={() => setChatInput("Summarize my selected email")}><Sparkles size={16} /><span>Summarize this email</span><ChevronRight size={15} /></button>
              <button className="suggestion-card" onClick={() => setChatInput("Show me my job and internship emails")}><Briefcase size={16} /><span>Find job opportunities</span><ChevronRight size={15} /></button>
              <button className="suggestion-card" onClick={() => setChatInput("Show me my unread emails")}><Inbox size={16} /><span>Find unread emails</span><ChevronRight size={15} /></button>
            </div>
            <div className="chat-messages">
              {chatMessages.map((message, index) => (
                <div key={index} className={`chat-message ${message.sender}`}>
                  {message.sender === "ai" && <div className="chat-avatar"><Sparkles size={14} /></div>}
                  <div className="chat-bubble">{message.text}</div>
                </div>
              ))}
              {chatLoading && <div className="chat-message ai"><div className="chat-avatar"><Sparkles size={14} /></div><div className="chat-bubble typing">Thinking...</div></div>}
            </div>
            <div className="chat-input-area">
              <div className="chat-input-box">
                <input placeholder="Ask anything about your emails..." value={chatInput} onChange={(event) => setChatInput(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter") handleSendMessage(); }} />
                <button className="send-chat-button" onClick={handleSendMessage} disabled={!chatInput.trim() || chatLoading} title="Send message"><SendHorizontal size={17} /></button>
              </div>
              <p className="ai-disclaimer">AI can make mistakes. Check important information.</p>
            </div>
          </aside>
        )}

        {!showAssistant && <button className="assistant-open-button" onClick={() => setShowAssistant(true)} title="Open AI assistant"><Sparkles size={20} /></button>}
      </div>

      {composeOpen && (
        <div className="modal-backdrop" onClick={(event) => { if (event.target === event.currentTarget) closeCompose(); }}>
          <div className="compose-modal">
            <div className="compose-modal-header">
              <div className="compose-modal-title"><div className="compose-modal-icon">{composeMode === "reply" ? <Reply size={18} /> : composeMode === "forward" ? <Forward size={18} /> : <Mail size={18} />}</div><div><h2>{composeTitle}</h2><p>Describe it below and let AI write the first draft</p></div></div>
              <button className="icon-button" onClick={closeCompose} title="Close"><X size={20} /></button>
            </div>
            <form onSubmit={handleComposeSend}>
              <div className="compose-fields">
                <label htmlFor="compose-ai">AI draft</label>
                <div className="compose-ai-row">
                  <input id="compose-ai" type="text" placeholder="e.g. Politely accept the interview invite for Friday" value={aiInstruction} onChange={(event) => setAiInstruction(event.target.value)} />
                  <button type="button" className="secondary-button" onClick={handleAiDraft} disabled={!aiInstruction.trim() || aiDrafting}><Sparkles size={15} /> {aiDrafting ? "Drafting..." : "Generate"}</button>
                </div>
                <label htmlFor="compose-recipient">To</label>
                <input id="compose-recipient" type="email" placeholder="Enter recipient email address" value={recipient} onChange={(event) => setRecipient(event.target.value)} />
                <label htmlFor="compose-subject">Subject</label>
                <input id="compose-subject" type="text" placeholder="Enter email subject" value={composeSubject} onChange={(event) => setComposeSubject(event.target.value)} />
                <label htmlFor="compose-message">Message</label>
                <textarea id="compose-message" placeholder="Write your message here..." value={composeBody} onChange={(event) => setComposeBody(event.target.value)} rows={9} />
                {composeError && <p className="compose-error">{composeError}</p>}
              </div>
              <div className="compose-modal-footer">
                <span>Emails are sent through your connected Gmail account.</span>
                <div>
                  <button type="button" className="secondary-button" onClick={saveDraft} disabled={aiDrafting}><Save size={15} /> Save Draft</button>
                  <button type="button" className="secondary-button" onClick={closeCompose}>Cancel</button>
                  <button type="submit" className="ai-action-button" disabled={aiDrafting}><Send size={15} /> {composeMode === "reply" ? "Send Reply" : composeMode === "forward" ? "Forward" : "Send"}</button>
                </div>
              </div>
            </form>
          </div>
        </div>
      )}

      {showSettings && (
        <div className="modal-backdrop" onClick={(event) => { if (event.target === event.currentTarget) setShowSettings(false); }}>
          <div className="settings-modal">
            <div className="compose-modal-header"><div><h2>Settings</h2><p>Customize your InboxIQ experience</p></div><button className="icon-button" onClick={() => setShowSettings(false)}><X size={20} /></button></div>
            <div className="settings-row"><div><strong>Gmail account</strong><small>{gmailStatus ? `Connected as ${gmailAccount}` : "Not connected"}</small></div><button className="secondary-button" onClick={connectGmail}>{gmailStatus ? "Reconnect" : "Connect Gmail"}</button></div>
            <div className="settings-row"><div><strong>Appearance</strong><small>Choose your preferred theme</small></div><button className="secondary-button" onClick={() => setDarkMode(!darkMode)}>{darkMode ? <Sun size={16} /> : <Moon size={16} />}{darkMode ? "Light mode" : "Dark mode"}</button></div>
            <div className="settings-row"><div><strong>Sort emails</strong><small>Choose which emails appear first</small></div><select value={sortOrder} onChange={(event) => setSortOrder(event.target.value)}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></div>
            <div className="settings-row"><div><strong>Assistant panel</strong><small>Show or hide the AI assistant</small></div><button className="secondary-button" onClick={() => { setShowAssistant(!showAssistant); setShowSettings(false); }}>{showAssistant ? "Hide assistant" : "Show assistant"}</button></div>
            <div className="settings-row"><div><strong>Local data</strong><small>Clear saved emails and drafts from this browser</small></div><button className="secondary-button danger-button" onClick={async () => { if (window.confirm("Clear locally saved drafts and reload emails?")) { setDrafts([]); localStorage.removeItem("inboxiq-drafts"); await loadEmails(); setSelectedIds([]); setNotice("Local data cleared and emails reloaded."); } }}><RotateCcw size={15} /> Reset local data</button></div>
            <p className="settings-note">Settings and local drafts are stored in this browser.</p>
          </div>
        </div>
      )}

      {notice && <div className="toast"><Check size={17} />{notice}</div>}
    </div>
  );
}

export default App;
