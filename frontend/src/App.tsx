
import { useState, useRef, useEffect, type FormEvent, type CSSProperties } from "react";
import "./App.css";
import Papa from "papaparse";

const API = "http://127.0.0.1:8000";

// STYLES
const styles: Record<string, CSSProperties> = {
  page: {
    minHeight: "100vh",
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    background: "#f1f5f9",
    fontFamily: "Arial, sans-serif",
  },

  loginCard: {
    width: "350px",
    maxWidth: "90%",
    padding: "35px",
    background: "white",
    borderRadius: "12px",
    boxShadow: "0 5px 25px rgba(0,0,0,0.1)",
  },

  heading: {
    textAlign: "center",
    color: "#1d4ed8",
  },

  subtitle: {
    textAlign: "center",
    color: "#64748b",
    marginBottom: "30px",
  },

  input: {
    width: "100%",
    padding: "12px",
    marginTop: "8px",
    marginBottom: "20px",
    boxSizing: "border-box",
    border: "1px solid #cbd5e1",
    borderRadius: "6px",
    fontFamily: "Arial, sans-serif",
  },

  button: {
    display: "block",
    padding: "12px",
    marginTop: "10px",
    background: "#2563eb",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    width: "100%",
  },

  secondaryButton: {
    display: "block",
    padding: "12px",
    marginTop: "10px",
    background: "#475569",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    width: "100%",
  },

  deleteButton: {
    display: "block",
    padding: "12px",
    marginTop: "8px",
    background: "#dc2626",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    width: "100%",
  },

  cancelButton: {
    display: "block",
    padding: "12px",
    marginTop: "8px",
    marginBottom: "15px",
    background: "#64748b",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    width: "100%",
  },

  successButton: {
    display: "block",
    padding: "12px",
    marginTop: "10px",
    background: "#15803d",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    width: "100%",
  },

  footer: {
    textAlign: "center",
    fontSize: "12px",
    color: "#64748b",
    marginTop: "25px",
  },

  dashboard: {
    minHeight: "100vh",
    padding: "30px",
    background: "#f1f5f9",
    fontFamily: "Arial, sans-serif",
  },

  pageContainer: {
    maxWidth: "900px",
    margin: "0 auto",
  },

  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: "40px",
  },

  logout: {
    padding: "10px 20px",
    background: "#dc2626",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
  },

  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
    gap: "20px",
    marginTop: "30px",
    alignItems: "start",
  },

  card: {
    padding: "25px",
    marginTop: "20px",
    background: "white",
    borderRadius: "10px",
    boxShadow: "0 3px 12px rgba(0,0,0,0.06)",
    minWidth: 0,
  },

  subjectItem: {
    padding: "12px",
    marginTop: "12px",
    background: "#f1f5f9",
    borderRadius: "6px",
    overflowWrap: "anywhere",
  },

  checkboxLabel: {
    display: "block",
    marginBottom: "10px",
    overflowWrap: "anywhere",
  },

  error: {
    color: "#dc2626",
    marginTop: "10px",
  },

  success: {
    color: "#15803d",
    marginTop: "10px",
  },

  info: {
    color: "#2563eb",
    marginTop: "10px",
    overflowWrap: "anywhere",
  },
};

type View =
  | "dashboard"
  | "syllabus"
  | "topics"
  | "questionBank"
  | "generator"
  | "examHistory";

type Subject = {
  id: number;
  name: string;
  subject_code: string;
  description?: string;
};

type Syllabus = {
  id: number;
  title: string;
  file_path?: string;
};

type Topic = {
  id: number;
  name: string;
  description?: string;
  unit_name?: string;
  subtopics?: string;
  syllabus_id: number;
};

type Question = {
  id: number;
  question_text: string;
  question_type: string;
  difficulty: string;
  marks: number;
  answer?: string;
  options?: string[] | null;
  topic_id: number;
};

type ExamHistory = {
  id: number;
  exam_title: string;
  exam_date: string;
  duration: string;
  total_marks: number;
  subject_id: number;
  syllabus_id: number;
  question_paper_path?: string;
  answer_key_path?: string;
  created_at?: string;
};
type BulkQuestionDraft = {
  question_text: string;
  question_type: string;
  difficulty: string;
  marks: number;
  answer: string;
  options: string[];
};

function App() {
  // LOGIN
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loggedIn, setLoggedIn] = useState(
    Boolean(localStorage.getItem("access_token"))
  );

  // NAVIGATION
  const [currentView, setCurrentView] = useState<View>("dashboard");
  const questionFormRef = useRef<HTMLDivElement>(null);
  // SUBJECTS
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [loadingSubjects, setLoadingSubjects] = useState(false);
  const [subjectError, setSubjectError] = useState("");
  const [selectedSubjectId, setSelectedSubjectId] = useState("");

  // SYLLABUS
  const [syllabusFile, setSyllabusFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [syllabi, setSyllabi] = useState<Syllabus[]>([]);
  const [loadingSyllabi, setLoadingSyllabi] = useState(false);
  const [extracting, setExtracting] = useState(false);
  const [extractMessage, setExtractMessage] = useState("");

  // TOPICS
  const [topics, setTopics] = useState<Topic[]>([]);
  const [loadingTopics, setLoadingTopics] = useState(false);
  const [topicMessage, setTopicMessage] = useState("");
  const [selectedSyllabusId, setSelectedSyllabusId] =
    useState<number | null>(null);

  // QUESTIONS
  const [questionText, setQuestionText] = useState("");
  const [questionType, setQuestionType] = useState("MCQ");
  const [difficulty, setDifficulty] = useState("Easy");
  const [questionMarks, setQuestionMarks] = useState("2");
  const [answer, setAnswer] = useState("");
  const [options, setOptions] = useState(["", "", "", ""]);
  const [selectedTopicId, setSelectedTopicId] = useState<number | null>(null);
  const [savingQuestion, setSavingQuestion] = useState(false);
  const [questionMessage, setQuestionMessage] = useState("");
  const [questions, setQuestions] = useState<Question[]>([]);
  const [loadingQuestions, setLoadingQuestions] = useState(false);
  const [questionListMessage, setQuestionListMessage] = useState("");
  const [editingQuestionId, setEditingQuestionId] =
    useState<number | null>(null);

  // QUESTION PAPER GENERATOR
  const [examTitle, setExamTitle] = useState("");
  const [examDate, setExamDate] = useState("");
  const [duration, setDuration] = useState("1 Hour");
  const [totalMarks, setTotalMarks] = useState("15");
  const [easyPercentage, setEasyPercentage] = useState("30");
  const [mediumPercentage, setMediumPercentage] = useState("40");
  const [hardPercentage, setHardPercentage] = useState("30");
  const [selectedTopicIds, setSelectedTopicIds] = useState<number[]>([]);
  const [mcqMarks, setMcqMarks] = useState("5");
  const [shortMarks, setShortMarks] = useState("5");
  const [longMarks, setLongMarks] = useState("5");
  const [generatingPaper, setGeneratingPaper] = useState(false);
  const [generatingAnswerKey, setGeneratingAnswerKey] = useState(false);
  const [generatorMessage, setGeneratorMessage] = useState("");
  const [examHistory, setExamHistory] = useState<ExamHistory[]>([]);
  // EXAM HISTORY FILTERS
  const [historySearch, setHistorySearch] = useState("");
  const [historySubject, setHistorySubject] = useState("all");
  const [historySort, setHistorySort] = useState("newest");
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [historyError, setHistoryError] = useState("");
  const [predictingDifficulty, setPredictingDifficulty] = useState(false);
  const [downloadingFile, setDownloadingFile] = useState<string | null>(null);
  const [topicSearch, setTopicSearch] = useState("");
  const [questionSearch, setQuestionSearch] = useState("");
  const [difficultyFilter, setDifficultyFilter] = useState("ALL");
  const [questionTypeFilter, setQuestionTypeFilter] = useState("ALL");
  const [savingBulkQuestions, setSavingBulkQuestions] = useState(false);
  const [bulkQuestionMessage, setBulkQuestionMessage] = useState("");
  // BULK QUESTION DRAFT HELPERS
  const createEmptyBulkQuestion = (): BulkQuestionDraft => ({
    question_text: "",
    question_type: "MCQ",
    difficulty: "Medium",
    marks: 2,
    answer: "",
    options: ["", "", "", ""],
  });

  const [bulkQuestions, setBulkQuestions] = useState<BulkQuestionDraft[]>([
    createEmptyBulkQuestion(),
  ]);

  const addBulkQuestion = () => {
    setBulkQuestions((prev) => [...prev, createEmptyBulkQuestion()]);
  };

  const removeBulkQuestion = (index: number) => {
    setBulkQuestions((prev) => prev.filter((_, i) => i !== index));
  };

  const updateBulkQuestion = (
    index: number,
    field: keyof BulkQuestionDraft,
    value: unknown
  ) => {
    setBulkQuestions((prev) =>
      prev.map((item, i) => (i === index ? { ...item, [field]: value } : item))
    );
  };

  const updateBulkOption = (
    questionIndex: number,
    optionIndex: number,
    value: string
  ) => {
    setBulkQuestions((prev) =>
      prev.map((item, i) => {
        if (i !== questionIndex) return item;
        const newOptions = [...item.options];
        newOptions[optionIndex] = value;
        return { ...item, options: newOptions };
      })
    );
  };

  const [predictionResult, setPredictionResult] = useState<{
    predicted_difficulty: string;
    confidence: number;
    subject?: string;
    model_type?: string;
    low_confidence?: boolean;
  } | null>(null);

  // COMMON HELPERS
  const getToken = () => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      throw new Error("Your session has expired. Please login again.");
    }

    return token;
  };

  const getErrorMessage = (detail: unknown, fallback: string) => {
    if (typeof detail === "string") return detail;

    if (detail && typeof detail === "object" && "message" in detail) {
      return String((detail as { message: unknown }).message);
    }

    return fallback;
  };

  const authHeaders = () => ({
    Authorization: `Bearer ${getToken()}`,
  });

  const resetQuestionForm = () => {
    setEditingQuestionId(null);
    setQuestionText("");
    setQuestionType("MCQ");
    setDifficulty("Easy");
    setQuestionMarks("2");
    setAnswer("");
    setOptions(["", "", "", ""]);
    setQuestionMessage("");
    setPredictionResult(null);
  };

  
const openPage = (view: View) => {
  setCurrentView(view);

  if (view === "generator" && subjects.length === 0) {
    fetchSubjects();
  }
};


  // LOGIN
  const handleLogin = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    const formData = new URLSearchParams();
    formData.append("username", email);
    formData.append("password", password);

    try {
      const response = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData,
      });

      const data = await response.json();
     
      if (!response.ok) {
        throw new Error(getErrorMessage(data.detail, "Login failed."));
      }

      localStorage.setItem("access_token", data.access_token);
      setLoggedIn(true);
      setPassword("");
      setCurrentView("dashboard");
    } catch (error) {
      alert(
        error instanceof Error ? error.message : "Cannot connect to backend."
      );
    }
  };

  // FETCH SUBJECTS
  const fetchSubjects = async () => {
    setLoadingSubjects(true);
    setSubjectError("");

    try {
      const response = await fetch(`${API}/subjects/`, {
        headers: authHeaders(),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          getErrorMessage(data.detail, "Could not load subjects.")
        );
      }

      setSubjects(data);
    } catch (error) {
      setSubjectError(
        error instanceof Error ? error.message : "Could not load subjects."
      );
    } finally {
      setLoadingSubjects(false);
    }
  };

  useEffect(() => {
    if (loggedIn) {
      fetchSubjects();
    }
  }, [loggedIn]);

  // CHANGE SUBJECT
  const changeSubject = (subjectId: string) => {
    setSelectedSubjectId(subjectId);
    setSyllabi([]);
    setTopics([]);
    setQuestions([]);
    setSelectedSyllabusId(null);
    setSelectedTopicId(null);
    setSelectedTopicIds([]);
    setUploadMessage("");
    setTopicMessage("");
    setQuestionListMessage("");
  };

  // UPLOAD SYLLABUS
  const uploadSyllabus = async () => {
    if (!selectedSubjectId) {
      setUploadMessage("Please select a subject.");
      return;
    }

    if (!syllabusFile) {
      setUploadMessage("Please select a PDF file.");
      return;
    }

    if (
      syllabusFile.type !== "application/pdf" &&
      !syllabusFile.name.toLowerCase().endsWith(".pdf")
    ) {
      setUploadMessage("Only PDF files are allowed.");
      return;
    }

    const formData = new FormData();
    formData.append("file", syllabusFile);

    setUploading(true);
    setUploadMessage("");

    try {
      const response = await fetch(
        `${API}/syllabus/subjects/${selectedSubjectId}/upload`,
        {
          method: "POST",
          headers: authHeaders(),
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          getErrorMessage(data.detail, "Syllabus upload failed.")
        );
      }

      setUploadMessage("Syllabus uploaded successfully!");
      setSyllabusFile(null);
      await fetchSyllabi();
    } catch (error) {
      setUploadMessage(
        error instanceof Error ? error.message : "Syllabus upload failed."
      );
    } finally {
      setUploading(false);
    }
  };

  // FETCH SYLLABI
  const fetchSyllabi = async () => {
    if (!selectedSubjectId) {
      setUploadMessage("Please select a subject first.");
      return;
    }

    setLoadingSyllabi(true);
    setUploadMessage("");

    try {
      const response = await fetch(
        `${API}/syllabus/subjects/${selectedSubjectId}`,
        { headers: authHeaders() }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          getErrorMessage(data.detail, "Could not load syllabus.")
        );
      }

      setSyllabi(data);
    } catch (error) {
      setUploadMessage(
        error instanceof Error ? error.message : "Could not load syllabi."
      );
    } finally {
      setLoadingSyllabi(false);
    }
  };


// FETCH EXAM HISTORY
const fetchExamHistory = async () => {
  setLoadingHistory(true);
  setHistoryError("");

  try {
    const response = await fetch(`${API}/exam-history/`, {
      method: "GET",
      headers: authHeaders(),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        getErrorMessage(data.detail, "Failed to load exam history.")
      );
    }

   if (!Array.isArray(data)) {
  throw new Error("Invalid exam history response.");
}

  setExamHistory(data);
  console.log("Exam history loaded:", data);
  console.log("Total exams:", data.length);
  } catch (error) {
    console.error("Exam history error:", error);

    setHistoryError(
      error instanceof Error
        ? error.message
        : "Unable to load exam history. Please try again."
    );
  } finally {
    setLoadingHistory(false);
  }
};

useEffect(() => {
  if (
    loggedIn &&
    (currentView === "dashboard" || currentView === "examHistory")
  ) {
    fetchExamHistory();
  }
}, [loggedIn, currentView]);
 
const downloadExamPDF = async (
  examId: number,
  fileType: "question-paper" | "answer-key"
) => {
  const downloadKey = `${examId}-${fileType}`;

  setDownloadingFile(downloadKey);

  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
      `${API}/pdf/history/${examId}/${fileType}`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (!response.ok) {
      let message = "Could not download PDF.";

      try {
        const errorData = await response.json();
        message = getErrorMessage(errorData.detail, message);
      } catch {
        // Keep the default error message.
      }

      throw new Error(message);
    }

    const blob = await response.blob();

    const fileURL = window.URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = fileURL;

    link.download =
      fileType === "question-paper"
        ? `Question_Paper_${examId}.pdf`
        : `Answer_Key_${examId}.pdf`;

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    window.URL.revokeObjectURL(fileURL);

  } catch (error) {
    console.error("PDF download error:", error);

    alert(
      error instanceof Error
        ? error.message
        : "Unable to download PDF."
    );

  } finally {
    setDownloadingFile(null);
  }
};

  // EXTRACT TOPICS
  const extractTopics = async (syllabusId: number) => {
    setExtracting(true);
    setExtractMessage("");

    try {
      const response = await fetch(
        `${API}/syllabus/${syllabusId}/extract-topics`,
        {
          method: "POST",
          headers: authHeaders(),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          getErrorMessage(data.detail, "Topic extraction failed.")
        );
      }

      setExtractMessage("Topics extracted successfully!");
      await fetchTopics(syllabusId);
    } catch (error) {
      setExtractMessage(
        error instanceof Error ? error.message : "Topic extraction failed."
      );
    } finally {
      setExtracting(false);
    }
  };

 
// FETCH TOPICS
const fetchTopics = async (syllabusId: number) => {
  setLoadingTopics(true);
  setTopicMessage("");

  setSelectedSyllabusId(syllabusId);
  setSelectedTopicIds([]);
  setTopics([]);

  try {
    const response = await fetch(
      `${API}/topics/syllabus/${syllabusId}`,
      { headers: authHeaders() }
    );

    const data = await response.json();
    console.log(
    "Is topic 435 present?",
    data.some((topic: any) => topic.id === 435)
    );

    console.log(
    "Topic 435 details:",
    data.find((topic: any) => topic.id === 435)
    );
        console.log("Selected syllabus ID:", syllabusId);
    console.log("Topics API response:", data);
    console.log("Is response an array?", Array.isArray(data));
    if (!response.ok) {
      throw new Error(
        getErrorMessage(data.detail, "Could not load topics.")
      );
    }

    setTopics(data);

    if (data.length === 0) {
      setTopicMessage("No topics found. Extract topics first.");
    }
  } catch (error) {
    setTopicMessage(
      error instanceof Error ? error.message : "Could not load topics."
    );
  } finally {
    setLoadingTopics(false);
  }
};

 
// FETCH QUESTIONS
const fetchQuestions = async (topicId: number) => {
  setSelectedTopicId(topicId);
  setLoadingQuestions(true);
  setQuestionListMessage("");
  setQuestions([]);

  try {
    const response = await fetch(
      `${API}/questions/topic/${topicId}`,
      { headers: authHeaders() }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        getErrorMessage(data.detail, "Could not load questions.")
      );
    }

    setQuestions(data);

    if (data.length === 0) {
      setQuestionListMessage("No questions found for this topic.");
    }
  } catch (error) {
    setQuestionListMessage(
      error instanceof Error ? error.message : "Could not load questions."
    );
  } finally {
    setLoadingQuestions(false);
  }
};

const filteredQuestions = questions.filter((question) => {
  const matchesSearch = question.question_text
    .toLowerCase()
    .includes(questionSearch.toLowerCase());

  const matchesDifficulty =
    difficultyFilter === "ALL" ||
    question.difficulty?.toUpperCase() === difficultyFilter;

  const matchesType =
    questionTypeFilter === "ALL" ||
    question.question_type === questionTypeFilter;

  return matchesSearch && matchesDifficulty && matchesType;
});
const totalQuestions = questions.length;

const easyQuestions = questions.filter(
  (q) => q.difficulty?.toUpperCase() === "EASY"
).length;

const mediumQuestions = questions.filter(
  (q) => q.difficulty?.toUpperCase() === "MEDIUM"
).length;

const hardQuestions = questions.filter(
  (q) => q.difficulty?.toUpperCase() === "HARD"
).length;
// EDIT EXISTING QUESTION
const editQuestion = (question: Question) => {
  setEditingQuestionId(question.id);
  setSelectedTopicId(question.topic_id);
  setQuestionText(question.question_text);
  setQuestionType(question.question_type);
  setDifficulty(question.difficulty);
  setQuestionMarks(String(question.marks));
  setAnswer(question.answer || "");
  setOptions(
    question.options && question.options.length === 4
      ? question.options
      : ["", "", "", ""]
  );
  setPredictionResult(null);

  setTimeout(() => {
    questionFormRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "center",
    });
  }, 100);
};
  // SAVE OR UPDATE QUESTION
  const saveQuestion = async () => {
    if (selectedTopicId === null) {
      setQuestionMessage("Please select a topic.");
      return;
    }

    if (!questionText.trim() || !answer.trim()) {
      setQuestionMessage("Enter the question and correct answer.");
      return;
    }

    if (!Number.isFinite(Number(questionMarks)) || Number(questionMarks) <= 0) {
      setQuestionMessage("Marks must be greater than zero.");
      return;
    }

    if (
      questionType === "MCQ" &&
      options.some((option) => !option.trim())
    ) {
      setQuestionMessage("Enter all four MCQ options.");
      return;
    }

    setSavingQuestion(true);
    setQuestionMessage("");

    try {
      const payload = {
        question_text: questionText.trim(),
        question_type: questionType,
        difficulty,
        marks: Number(questionMarks),
        answer: answer.trim(),
        options: questionType === "MCQ" ? options : null,
        topic_id: selectedTopicId,
      };

      const response = await fetch(
        editingQuestionId !== null
          ? `${API}/questions/${editingQuestionId}`
          : `${API}/questions/`,
        {
          method: editingQuestionId !== null ? "PUT" : "POST",
          headers: {
            ...authHeaders(),
            "Content-Type": "application/json",
          },
          body: JSON.stringify(payload),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          getErrorMessage(data.detail, "Could not save question.")
        );
      }

      setQuestionMessage(
        editingQuestionId !== null
          ? "Question updated successfully!"
          : "Question added successfully!"
      );

      resetQuestionForm();
      await fetchQuestions(selectedTopicId);
    } catch (error) {
      setQuestionMessage(
        error instanceof Error ? error.message : "Could not save question."
      );
    } finally {
      setSavingQuestion(false);
    }
  };

 // BULK SAVE QUESTIONS
const saveBulkQuestions = async (
  bulkQuestions: Array<{
    question_text: string;
    question_type: string;
    difficulty: string;
    marks: number;
    answer: string;
    options: string[] | null;
  }>
) => {
  if (selectedTopicId === null) {
    setBulkQuestionMessage("Please select a topic.");
    return;
  }

  if (bulkQuestions.length === 0) {
    setBulkQuestionMessage("Please add at least one question.");
    return;
  }

  for (const question of bulkQuestions) {
    if (
      !question.question_text.trim() ||
      !question.answer.trim() ||
      !Number.isFinite(question.marks) ||
      question.marks <= 0
    ) {
      setBulkQuestionMessage(
        "Please check all questions, answers and marks."
      );
      return;
    }

    if (
      question.question_type === "MCQ" &&
      (!question.options ||
        question.options.length !== 4 ||
        question.options.some((option) => !option.trim()))
    ) {
      setBulkQuestionMessage(
        "Each MCQ must have four complete options."
      );
      return;
    }
  }

  setSavingBulkQuestions(true);
  setBulkQuestionMessage("");

  try {
    const payload = {
      questions: bulkQuestions.map((question) => ({
        ...question,
        topic_id: selectedTopicId,
        options:
          question.question_type === "MCQ"
            ? question.options
            : null,
      })),
    };

    const response = await fetch(`${API}/questions/bulk`, {
      method: "POST",
      headers: {
        ...authHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        getErrorMessage(data.detail, "Bulk question creation failed.")
      );
    }

    setBulkQuestionMessage(
  `${bulkQuestions.length} questions created successfully!`
    );

    await fetchQuestions(selectedTopicId);

    // Reset the bulk form
    setBulkQuestions([createEmptyBulkQuestion()]);

    await fetchQuestions(selectedTopicId);

  } catch (error) {
    setBulkQuestionMessage(
      error instanceof Error
        ? error.message
        : "Could not create questions."
    );
  } finally {
    setSavingBulkQuestions(false);
  }
};
// CSV QUESTION UPLOAD
// CSV QUESTION UPLOAD
const handleCSVUpload = (
  e: React.ChangeEvent<HTMLInputElement>
) => {
  const file = e.target.files?.[0];

  if (!file) return;

  Papa.parse<Record<string, string>>(file, {
    header: true,
    skipEmptyLines: true,

    transformHeader: (header) =>
      header.trim().toLowerCase(),

    complete: (results) => {
      if (results.errors.length > 0) {
        setBulkQuestionMessage(
          "CSV parsing failed. Please check your file format."
        );
        return;
      }

      const requiredHeaders = [
        "question_text",
        "question_type",
        "difficulty",
        "marks",
        "answer"
      ];

      const headers = results.meta.fields || [];

      const missingHeaders = requiredHeaders.filter(
        (header) => !headers.includes(header)
      );

      if (missingHeaders.length > 0) {
        setBulkQuestionMessage(
          `Missing columns: ${missingHeaders.join(", ")}`
        );
        return;
      }

      const importedQuestions: BulkQuestionDraft[] =
        results.data.map((row) => ({
          question_text: row.question_text?.trim() || "",
          question_type:
            row.question_type?.trim().toUpperCase() || "MCQ",
          difficulty:
            row.difficulty?.trim() || "Medium",
          marks: Number(row.marks),
          answer: row.answer?.trim() || "",
          options: [
            row.option1?.trim() || "",
            row.option2?.trim() || "",
            row.option3?.trim() || "",
            row.option4?.trim() || ""
          ]
        }));

      if (importedQuestions.length === 0) {
        setBulkQuestionMessage("No questions found in CSV.");
        return;
      }

      // VALIDATE IMPORTED QUESTIONS
const invalidRows = importedQuestions
  .map((question, index) => {
    if (!question.question_text.trim()) {
      return index + 1;
    }

    if (!question.answer.trim()) {
      return index + 1;
    }

    if (!Number.isFinite(question.marks) || question.marks <= 0) {
      return index + 1;
    }

    if (
      !["MCQ", "SHORT_ANSWER", "LONG_ANSWER"].includes(
        question.question_type
      )
    ) {
      return index + 1;
    }

    if (
      !["Easy", "Medium", "Hard"].includes(question.difficulty)
    ) {
      return index + 1;
    }

    if (
      question.question_type === "MCQ" &&
      (
        question.options.length !== 4 ||
        question.options.some(option => !option.trim())
      )
    ) {
      return index + 1;
    }

    return null;
  })
  .filter((row): row is number => row !== null);

if (invalidRows.length > 0) {
  setBulkQuestionMessage(
    `Invalid CSV data in question rows: ${invalidRows.join(", ")}`
  );
  return;
}

      setBulkQuestions(importedQuestions);

      setBulkQuestionMessage(
        `${importedQuestions.length} questions imported successfully!`
      );
    },

    error: () => {
      setBulkQuestionMessage("Could not read CSV file.");
    }
  });

  e.target.value = "";
};

// DOWNLOAD CSV TEMPLATE
const downloadCSVTemplate = () => {
  const csvContent = [
    "question_text,question_type,difficulty,marks,answer,option1,option2,option3,option4",
    '"What is binary search?",MCQ,Medium,2,"A searching algorithm",O(n),O(log n),O(n^2),O(1)',
    '"Explain stacks and queues.",SHORT_ANSWER,Medium,3,"Stack uses LIFO; queue uses FIFO",,,,'
  ].join("\n");

  const blob = new Blob([csvContent], {
    type: "text/csv;charset=utf-8;"
  });

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = "question_template.csv";
  link.click();

  URL.revokeObjectURL(url);
};

const predictQuestionDifficulty = async () => {
  if (!questionText.trim()) {
    alert("Please enter a question first.");
    return;
  }

  if (!questionMarks || Number(questionMarks) <= 0) {
    alert("Please enter valid marks.");
    return;
  }

  if (!selectedTopicId) {
    alert("Please select a topic first.");
    return;
  }

  const selectedTopic = topics.find(
    (topic) => topic.id === Number(selectedTopicId)
  );

  if (!selectedTopic) {
    alert("Selected topic was not found.");
    return;
  }

  setPredictingDifficulty(true);
  setPredictionResult(null);

  try {
    const response = await fetch(
      `${API}/ml/predict-difficulty`,
      {
        method: "POST",
        headers: {
          ...authHeaders(),
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question_text: questionText.trim(),
          question_type: questionType,
          marks: Number(questionMarks),
          topic_name: selectedTopic.name,
          topic_id: Number(selectedTopicId),
        }),
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        getErrorMessage(
          data.detail,
          "Difficulty prediction failed."
        )
      );
    }

    if (!data.predicted_difficulty) {
      throw new Error("Invalid prediction response from server.");
    }

    setPredictionResult(data);
    setDifficulty(data.predicted_difficulty);

  } catch (error) {
    console.error("Prediction error:", error);

    alert(
      error instanceof Error
        ? error.message
        : "Unable to predict difficulty."
    );

  } finally {
    setPredictingDifficulty(false);
  }
};


  // DELETE QUESTION
  const deleteQuestion = async (questionId: number) => {
    if (!window.confirm("Are you sure you want to delete this question?")) {
      return;
    }

    try {
      const response = await fetch(`${API}/questions/${questionId}`, {
        method: "DELETE",
        headers: authHeaders(),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(
          getErrorMessage(data.detail, "Could not delete question.")
        );
      }

      setQuestions((previous) =>
        previous.filter((question) => question.id !== questionId)
      );
      setQuestionListMessage("Question deleted successfully.");
    } catch (error) {
      setQuestionListMessage(
        error instanceof Error ? error.message : "Could not delete question."
      );
    }
  };

  // SELECT TOPICS FOR PAPER
  const handleTopicSelection = (topicId: number) => {
    setSelectedTopicIds((previous) =>
      previous.includes(topicId)
        ? previous.filter((id) => id !== topicId)
        : [...previous, topicId]
    );
  };

  // BUILD GENERATOR PAYLOAD
  const buildGeneratorPayload = () => {
    if (!examTitle.trim()) {
      throw new Error("Please enter the exam title.");
    }

    if (!examDate) {
      throw new Error("Please select the exam date.");
    }

    if (selectedSyllabusId === null) {
      throw new Error("Please load topics for a syllabus first.");
    }

    if (selectedTopicIds.length === 0) {
      throw new Error("Please select at least one topic.");
    }

    const easy = Number(easyPercentage);
    const medium = Number(mediumPercentage);
    const hard = Number(hardPercentage);

    if (
      [easy, medium, hard].some((value) => !Number.isFinite(value) || value < 0) ||
      Math.abs(easy + medium + hard - 100) > 0.001
    ) {
      throw new Error("Difficulty percentages must add up to 100.");
    }

    const mcq = Number(mcqMarks);
    const short = Number(shortMarks);
    const long = Number(longMarks);
    const total = Number(totalMarks);

    if (
      !Number.isFinite(total) ||
      total <= 0 ||
      [mcq, short, long].some(
        (value) => !Number.isFinite(value) || value < 0
      )
    ) {
      throw new Error("Enter valid marks.");
    }

    if (Math.abs(mcq + short + long - total) > 0.001) {
      throw new Error("Section marks must add up to Total Marks.");
    }

    const sections = [
      ...(mcq > 0 ? [{ question_type: "MCQ", marks: mcq }] : []),
      ...(short > 0
        ? [{ question_type: "SHORT_ANSWER", marks: short }]
        : []),
      ...(long > 0
        ? [{ question_type: "LONG_ANSWER", marks: long }]
        : []),
    ];

    if (sections.length === 0) {
      throw new Error("Enter marks for at least one section.");
    }

    return {
      syllabus_id: selectedSyllabusId,
      exam_title: examTitle.trim(),
      exam_date: examDate,
      duration,
      total_marks: total,
      easy_percentage: easy,
      medium_percentage: medium,
      hard_percentage: hard,
      topic_ids: selectedTopicIds,
      sections,
    };
  };


  // DOWNLOAD COMPLETE EXAM
  const downloadCompleteExam = async () => {
    setGeneratingPaper(true);
    setGeneratingAnswerKey(true);
    setGeneratorMessage("");

    try {
      const payload = buildGeneratorPayload();

      const response = await fetch(`${API}/pdf/generate-complete`, {
        method: "POST",
        headers: {
          ...authHeaders(),
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const contentType = response.headers.get("content-type") || "";
        let message = "Complete exam generation failed.";

        if (contentType.includes("application/json")) {
          const data = await response.json();
          message = getErrorMessage(data.detail, message);
        } else {
          const errorText = await response.text();

          if (errorText.trim()) {
            message = errorText;
          }
        }

        throw new Error(message);
      }

      const contentType = response.headers.get("content-type") || "";

      if (!contentType.includes("application/zip")) {
        throw new Error("The server did not return a valid ZIP file.");
      }

      const blob = await response.blob();

      if (blob.size === 0) {
        throw new Error("The generated ZIP file is empty.");
      }

      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = "Complete_Exam.zip";

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        window.URL.revokeObjectURL(url);
      }, 1000);

      setGeneratorMessage(
        "Question paper and matching answer key downloaded successfully!"
      );
    } catch (error) {
      setGeneratorMessage(
        error instanceof Error
          ? error.message
          : "Complete exam generation failed."
      );
    } finally {
      setGeneratingPaper(false);
      setGeneratingAnswerKey(false);
    }
  };

  // GENERATE QUESTION PAPER
  const generateQuestionPaper = async () => {
    await downloadCompleteExam();
  };

  // GENERATE ANSWER KEY
  
  // DOWNLOAD PDF
 
  // LOGOUT
  const handleLogout = () => {
    localStorage.removeItem("access_token");
    setLoggedIn(false);
    setCurrentView("dashboard");
    setEmail("");
    setPassword("");
    setSubjects([]);
    setSyllabi([]);
    setTopics([]);
    setQuestions([]);
    setSelectedSubjectId("");
    setSelectedTopicId(null);
    setSelectedSyllabusId(null);
    setSelectedTopicIds([]);
    resetQuestionForm();
  };


// QUESTION DIFFICULTY STATISTICS
const difficultyStats = [
  {
    label: "Easy",
    count: questions.filter(
      (q) => (q.difficulty || "").toLowerCase() === "easy"
    ).length,
    color: "#16a34a",
  },
  {
    label: "Medium",
    count: questions.filter(
      (q) => (q.difficulty || "").toLowerCase() === "medium"
    ).length,
    color: "#f59e0b",
  },
  {
    label: "Hard",
    count: questions.filter(
      (q) => (q.difficulty || "").toLowerCase() === "hard"
    ).length,
    color: "#dc2626",
  },
];

// TOTAL QUESTIONS WITH RECOGNIZED DIFFICULTY
const totalDifficultyQuestions = difficultyStats.reduce(
  (total, item) => total + item.count,
  0
);



// EXAM STATISTICS

const totalExamsGenerated = examHistory.length;

const totalExamMarks = examHistory.reduce(
  (total, exam) => total + Number(exam.total_marks || 0),
  0
);

const averageExamMarks =
  totalExamsGenerated > 0
    ? (totalExamMarks / totalExamsGenerated).toFixed(1)
    : "0";

const recentExams = [...examHistory]
  .sort((a, b) => {
    const dateA = new Date(a.created_at || a.exam_date).getTime();
    const dateB = new Date(b.created_at || b.exam_date).getTime();

    return (
      (Number.isFinite(dateB) ? dateB : 0) -
      (Number.isFinite(dateA) ? dateA : 0)
    );
  })
  .slice(0, 4);

const analyticsCard = (
  <div className="analytics-card">
    <div className="analytics-header">
      <div>
        <span className="page-eyebrow">QUESTION BANK INSIGHTS</span>
        <h3>Question Difficulty Analytics</h3>
        <p>Understand the distribution of your academic questions.</p>
      </div>

      <div className="analytics-total-box">
        <strong>{totalDifficultyQuestions}</strong>
        <span>Total Questions</span>
      </div>
    </div>

    {totalDifficultyQuestions > 0 && (
      <div className="analytics-distribution">
        <div className="analytics-distribution-bar">
          {difficultyStats.map((item) => {
            const percentage =
              (item.count / totalDifficultyQuestions) * 100;

            return (
              <div
                key={item.label}
                title={`${item.label}: ${percentage.toFixed(1)}%`}
                style={{
                  width: `${percentage}%`,
                  backgroundColor: item.color,
                }}
              />
            );
          })}
        </div>

        <div className="analytics-legend">
          {difficultyStats.map((item) => (
            <div key={item.label}>
              <span
                className="analytics-legend-dot"
                style={{ backgroundColor: item.color }}
              />
              <span>{item.label}</span>
            </div>
          ))}
        </div>
      </div>
    )}

    <div className="difficulty-chart">
      {difficultyStats.map((item) => {
        const percentage =
          totalDifficultyQuestions > 0
            ? (item.count / totalDifficultyQuestions) * 100
            : 0;

        return (
          <div className="difficulty-row" key={item.label}>
            <div className="difficulty-info">
              <div className="difficulty-label">
                <span
                  className="analytics-legend-dot"
                  style={{ backgroundColor: item.color }}
                />
                <strong>{item.label}</strong>
              </div>

              <span>
                {item.count} Questions ({percentage.toFixed(1)}%)
              </span>
            </div>

            <div className="difficulty-track">
              <div
                className="difficulty-progress"
                style={{
                  width: `${percentage}%`,
                  backgroundColor: item.color,
                }}
              />
            </div>
          </div>
        );
      })}
    </div>

    {totalDifficultyQuestions === 0 && (
      <div className="analytics-empty">
        <span>📊</span>
        <p>
          No questions available yet. Add questions to your question bank
          to view difficulty analytics.
        </p>
      </div>
    )}

    <div className="analytics-footer">
      <span>📈</span>
      Statistics are based on your current question bank.
    </div>
  </div>
);

// EXAM STATISTICS

const examStatisticsCard = (
  <div className="exam-statistics-card">
    <div className="statistics-header">
      <div>
        <span className="page-eyebrow">EXAMINATION OVERVIEW</span>
        <h3>Exam Statistics</h3>
        <p>A quick overview of your generated examination papers.</p>
      </div>
    </div>

    <div className="exam-statistics-grid">
      <div className="exam-stat-item">
        <span className="exam-stat-icon">📄</span>
        <div>
          <strong>{totalExamsGenerated}</strong>
          <span>Exams Generated</span>
        </div>
      </div>

      <div className="exam-stat-item">
        <span className="exam-stat-icon">🎯</span>
        <div>
          <strong>{totalExamMarks}</strong>
          <span>Combined Exam Marks</span>
        </div>
      </div>

      <div className="exam-stat-item">
        <span className="exam-stat-icon">📊</span>
        <div>
          <strong>{averageExamMarks}</strong>
          <span>Average Exam Marks</span>
        </div>
      </div>
    </div>

    <div className="recent-exam-activity">
      <h4>Recent Exam Activity</h4>

      {recentExams.length > 0 ? (
        <div className="activity-list">
          {recentExams.map((exam) => (
            <div className="activity-item" key={exam.id}>
              <div>
                <strong>{exam.exam_title}</strong>
                <span>
                  {exam.exam_date
                    ? new Date(exam.exam_date).toLocaleDateString()
                    : "Date not available"}
                </span>
              </div>
              <span className="activity-marks">
                {exam.total_marks} Marks
              </span>
            </div>
          ))}
        </div>
      ) : (
        <p className="activity-empty">
          No examinations have been generated yet.
        </p>
      )}
    </div>
  </div>
);

  // REUSABLE SUBJECT SELECTOR
  const subjectSelector = (
    <div style={styles.card}>
      <h3>Select Subject</h3>
      <select
        value={selectedSubjectId}
        onChange={(e) => changeSubject(e.target.value)}
        style={styles.input}
      >
        <option value="">Choose Subject</option>
        {subjects.map((subject) => (
          <option key={subject.id} value={subject.id}>
            {subject.name} ({subject.subject_code})
          </option>
        ))}
      </select>

      <button
        style={styles.secondaryButton}
        onClick={fetchSubjects}
        disabled={loadingSubjects}
      >
        {loadingSubjects ? "Loading Subjects..." : "Refresh Subjects"}
      </button>

      {subjectError && <p style={styles.error}>{subjectError}</p>}
    </div>
  );

  // REUSABLE SYLLABUS LOADER
  const syllabusLoader = (
    <div style={styles.card}>
      <h3>Select Syllabus</h3>

      <button
        style={styles.button}
        onClick={fetchSyllabi}
        disabled={loadingSyllabi || !selectedSubjectId}
      >
        {loadingSyllabi ? "Loading Syllabus..." : "Load Syllabus"}
      </button>

      {syllabi.map((syllabus) => (
        <div key={syllabus.id} style={styles.subjectItem}>
          <strong>{syllabus.title}</strong>
          <p>Syllabus ID: {syllabus.id}</p>
          <button
            style={styles.button}
            onClick={() => fetchTopics(syllabus.id)}
            disabled={loadingTopics}
          >
            {loadingTopics && selectedSyllabusId === syllabus.id
              ? "Loading Topics..."
              : "View Topics"}
          </button>
        </div>
      ))}

      {!loadingSyllabi && selectedSubjectId && syllabi.length === 0 && (
        <p>No syllabus found for this subject.</p>
      )}
    </div>
  );

  // QUESTION FORM
  const questionForm = (
    <div style={styles.card}>
      <h3>
        {editingQuestionId !== null ? "Edit Question" : "Add New Question"}
      </h3>

      <p>Selected Topic ID: {selectedTopicId ?? "None"}</p>

      <label>Question</label>
      <textarea
        value={questionText}
        onChange={(e) => setQuestionText(e.target.value)}
        placeholder="Enter your question"
        style={styles.input}
      />

      <button
  type="button"
  style={styles.button}
  onClick={predictQuestionDifficulty}
  disabled={predictingDifficulty}
>
  {predictingDifficulty
    ? "Predicting..."
    : "🤖 Predict Difficulty Using AI"}
</button>


{predictionResult && (
  <div style={styles.info}>
    <h4>AI Prediction Result</h4>

    {predictionResult.subject && (
      <p>
        Subject: <strong>{predictionResult.subject}</strong>
      </p>
    )}

    <p>
      Predicted Difficulty:{" "}
      <strong>{predictionResult.predicted_difficulty}</strong>
    </p>

    <p>
      Confidence:{" "}
      <strong>{predictionResult.confidence}%</strong>
    </p>

    {predictionResult.model_type && (
      <p>
        AI Model: <strong>{predictionResult.model_type}</strong>
      </p>
    )}

    {predictionResult.low_confidence && (
      <p style={{ color: "#d97706", fontWeight: "bold" }}>
        Warning: Low prediction confidence.
        Please review the predicted difficulty manually.
      </p>
    )}

    <p>
      Difficulty has been updated automatically.
      You can change it manually below.
    </p>
  </div>
)}


      <label>Question Type</label>
      <select
        value={questionType}
        onChange={(e) => setQuestionType(e.target.value)}
        style={styles.input}
      >
        <option value="MCQ">MCQ</option>
        <option value="SHORT_ANSWER">Short Answer</option>
        <option value="LONG_ANSWER">Long Answer</option>
      </select>

      <label>Difficulty</label>
      <select
        value={difficulty}
        onChange={(e) => setDifficulty(e.target.value)}
        style={styles.input}
      >
        <option value="Easy">Easy</option>
        <option value="Medium">Medium</option>
        <option value="Hard">Hard</option>
      </select>

      <label>Marks</label>
      <input
        type="number"
        min="1"
        value={questionMarks}
        onChange={(e) => setQuestionMarks(e.target.value)}
        style={styles.input}
      />

      {questionType === "MCQ" && (
        <>
          <h4>Four Options</h4>
          {options.map((option, index) => (
            <input
              key={index}
              type="text"
              placeholder={`Option ${index + 1}`}
              value={option}
              onChange={(e) => {
                const updated = [...options];
                updated[index] = e.target.value;
                setOptions(updated);
              }}
              style={styles.input}
            />
          ))}
        </>
      )}

      <label>Correct Answer / Model Answer</label>
      <textarea
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        placeholder="Enter the correct answer"
        style={styles.input}
      />

      <button
        type="button"
        style={styles.button}
        onClick={saveQuestion}
        disabled={savingQuestion}
      >
        {savingQuestion
          ? "Saving..."
          : editingQuestionId !== null
            ? "Update Question"
            : "Save Question"}
      </button>

      <button
        type="button"
        style={styles.cancelButton}
        onClick={() => {
          resetQuestionForm();
          setSelectedTopicId(null);
        }}
      >
        {editingQuestionId !== null ? "Cancel Edit" : "Cancel"}
      </button>

      {questionMessage && <p style={styles.info}>{questionMessage}</p>}
    </div>
  );

  // LOGIN PAGE
  if (!loggedIn) {
    return (
      <div style={styles.page}>
        <div style={styles.loginCard}>
          <h1 style={styles.heading}>AIExamGenerator</h1>
          <p style={styles.subtitle}>Faculty Login Portal</p>

          <form onSubmit={handleLogin}>
            <label>Email Address</label>
            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              style={styles.input}
            />

            <label>Password</label>
            <input
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              style={styles.input}
            />

            <button type="submit" style={styles.button}>
              Login
            </button>
          </form>

          <p style={styles.footer}>
            Lovely Professional University
            <br />
            School of Computer Science and Engineering
          </p>
        </div>
      </div>
    );
  }

  // FILTER AND SORT EXAM HISTORY
const filteredExamHistory = [...examHistory]
  .filter((exam) => {
    const search = historySearch.trim().toLowerCase();

    const matchesSearch =
      !search ||
      exam.exam_title.toLowerCase().includes(search);

    const matchesSubject =
      historySubject === "all" ||
      String(exam.subject_id) === historySubject;

    return matchesSearch && matchesSubject;
  })
  .sort((a, b) => {
    const dateA = new Date(
      a.created_at || a.exam_date
    ).getTime();

    const dateB = new Date(
      b.created_at || b.exam_date
    ).getTime();

    return historySort === "newest"
      ? dateB - dateA
      : dateA - dateB;
  });
  // MAIN APPLICATION
  return (
    <div className="app-layout">
     
<aside className="app-sidebar">

  {/* BRAND */}
  <div className="sidebar-brand">
    <div className="brand-icon">🎓</div>

    <div className="brand-details">
      <h2>AIExamGenerator</h2>
      <span>FACULTY WORKSPACE</span>
    </div>
  </div>

  {/* NAVIGATION */}
  <nav className="sidebar-menu" aria-label="Main navigation">

    <p className="sidebar-label">MAIN MENU</p>

    <button
      type="button"
      className={`sidebar-link ${currentView === "dashboard" ? "active" : ""}`}
      onClick={() => openPage("dashboard")}
    >
      <span className="nav-icon">⌂</span>
      <span>Dashboard</span>
    </button>

    <p className="sidebar-label">QUESTION MANAGEMENT</p>

    <button
      type="button"
      className={`sidebar-link ${currentView === "syllabus" ? "active" : ""}`}
      onClick={() => openPage("syllabus")}
    >
      <span className="nav-icon">📄</span>
      <span>Syllabus</span>
    </button>

    <button
      type="button"
      className={`sidebar-link ${currentView === "topics" ? "active" : ""}`}
      onClick={() => openPage("topics")}
    >
      <span className="nav-icon">📚</span>
      <span>Topics</span>
    </button>

    <button
      type="button"
      className={`sidebar-link ${currentView === "questionBank" ? "active" : ""}`}
      onClick={() => openPage("questionBank")}
    >
      <span className="nav-icon">❓</span>
      <span>Question Bank</span>
    </button>

    <p className="sidebar-label">EXAM MANAGEMENT</p>

    <button
      type="button"
      className={`sidebar-link ${currentView === "generator" ? "active" : ""}`}
      onClick={() => openPage("generator")}
    >
      <span className="nav-icon">⚡</span>
      <span>Exam Generator</span>
    </button>

    <button
      type="button"
      className={`sidebar-link ${currentView === "examHistory" ? "active" : ""}`}
      onClick={() => openPage("examHistory")}
    >
      <span className="nav-icon">🕘</span>
      <span>Exam History</span>
    </button>

  </nav>

  {/* SIDEBAR BOTTOM */}
  <div className="sidebar-bottom">

    <div className="sidebar-user">
      <div className="sidebar-user-avatar">👨‍🏫</div>
      <div className="sidebar-user-info">
        <strong>Faculty Workspace</strong>
        <span>Academic Portal</span>
      </div>
    </div>

    <button
      type="button"
      className="sidebar-logout"
      onClick={handleLogout}
    >
      <span>↪</span>
      Logout
    </button>

  </div>

</aside>

      <main className="app-main">
        
<header className="app-topbar">

  <div className="topbar-left">
    <div className="topbar-breadcrumb">
      <span>Workspace</span>
      <span className="breadcrumb-separator">/</span>
      <span className="breadcrumb-current">
        {{
          dashboard: "Dashboard",
          syllabus: "Syllabus Management",
          topics: "Topics Management",
          questionBank: "Question Bank",
          generator: "AI Exam Generator",
          examHistory: "Exam History",
        }[currentView]}
      </span>
    </div>

    <h2>
      {{
        dashboard: "Dashboard Overview",
        syllabus: "Syllabus Management",
        topics: "Topics Management",
        questionBank: "Question Bank",
        generator: "AI Exam Generator",
        examHistory: "Exam History",
      }[currentView]}
    </h2>

    <p>
      {{
        dashboard: "Welcome back! Here's your academic workspace overview.",
        syllabus: "Upload and organize your academic syllabus documents.",
        topics: "Manage and organize topics extracted from your syllabus.",
        questionBank: "Create, manage and organize examination questions.",
        generator: "Generate customized examination papers using AI.",
        examHistory: "Access and manage your previously generated exams.",
      }[currentView]}
    </p>
  </div>

  <div className="topbar-right">

    <div className="topbar-status">
      <span className="status-indicator"></span>
      System Online
    </div>

    <div className="topbar-profile">
      <div className="topbar-avatar">👨‍🏫</div>

      <div className="topbar-profile-info">
        <strong>Faculty</strong>
        <span>Administrator</span>
      </div>
    </div>

  </div>

</header>

    
{/* DASHBOARD PAGE */}
{currentView === "dashboard" && (
  <div className="dashboard-page">

    {/* WELCOME HEADER */}
    <div className="welcome-section">
      <div className="welcome-content">
        <span className="welcome-badge">ACADEMIC WORKSPACE</span>
        <h1>Welcome to AIExamGenerator 👋</h1>
        <p>
          Your intelligent workspace for managing syllabi,
          organizing questions and generating examination papers.
        </p>
      </div>

      <div className="welcome-icon">🎓</div>
    </div>

    {/* STATISTICS */}
    <div className="dashboard-stats">

      <div className="stat-card">
        <div className="stat-icon purple">📚</div>
        <div>
          <p>Total Subjects</p>
          <h2>{subjects.length}</h2>
          <span>Available subjects</span>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon blue">📄</div>
        <div>
          <p>Total Syllabus</p>
          <h2>{syllabi.length}</h2>
          <span>Uploaded syllabus</span>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon green">📖</div>
        <div>
          <p>Total Topics</p>
          <h2>{topics.length}</h2>
          <span>Extracted topics</span>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon orange">❓</div>
        <div>
          <p>Total Questions</p>
          <h2>{questions.length}</h2>
          <span>Question bank</span>
        </div>
      </div>
            <div className="stat-card">
        <div className="stat-icon purple">📜</div>
        <div>
          <p>Generated Exams</p>
          <h2>{examHistory.length}</h2>
          <span>Total examinations created</span>
        </div>
      </div>
    </div>

    {/* ANALYTICS */}
    {analyticsCard}
    {examStatisticsCard}
    {/* QUICK ACTIONS */}
    <div className="section-heading">
      <div>
        <h2>Quick Actions</h2>
        <p>Everything you need to manage your examinations.</p>
      </div>
    </div>

    <div className="action-grid">

      <button
        type="button"
        className="action-card"
        onClick={() => openPage("syllabus")}
      >
        <div className="action-icon blue">📚</div>
        <h3>Syllabus Management</h3>
        <p>Upload syllabi and manage academic documents.</p>
        <span>Open Syllabus →</span>
      </button>

      <button
        type="button"
        className="action-card"
        onClick={() => openPage("topics")}
      >
        <div className="action-icon purple">☷</div>
        <h3>Topic Management</h3>
        <p>Extract, organize and manage syllabus topics.</p>
        <span>Manage Topics →</span>
      </button>

      <button
        type="button"
        className="action-card"
        onClick={() => openPage("questionBank")}
      >
        <div className="action-icon orange">❓</div>
        <h3>Question Bank</h3>
        <p>Create, edit and organize examination questions.</p>
        <span>Open Question Bank →</span>
      </button>

      <button
        type="button"
        className="action-card"
        onClick={() => openPage("examHistory")}
      >
        <div className="action-icon purple">📜</div>
        <h3>Exam History</h3>
        <p>Access and download previously generated papers.</p>
        <span>View Exam History →</span>
      </button>

    </div>

    {/* RECENT EXAM ACTIVITY */}
    <div className="recent-exams-card">

     
<div className="recent-exams-header">
  <div>
    <h3>Recent Exam Activity</h3>
    <p>Keep track of your recently generated question papers.</p>
  </div>

  <div className="recent-exams-header-actions">
    <button
      type="button"
      className="secondary-button"
      onClick={fetchExamHistory}
      disabled={loadingHistory}
    >
      {loadingHistory ? "Refreshing..." : "↻ Refresh"}
    </button>

    <button
      type="button"
      className="secondary-button"
      onClick={() => openPage("examHistory")}
    >
      View All →
    </button>
  </div>
</div>


      {loadingHistory ? (

      <div className="recent-exams-empty">
        <div className="empty-icon">⏳</div>
        <h4>Loading Recent Examinations</h4>
        <p>Please wait while we retrieve your exam records.</p>
      </div>

    ) : historyError ? (

      <div className="recent-exams-empty">
        <div className="empty-icon">⚠️</div>
        <h4>Unable to Load Recent Examinations</h4>
        <p>{historyError}</p>

        <button
          type="button"
          className="empty-action-button"
          onClick={fetchExamHistory}
        >
          Try Again
        </button>
      </div>

    ) : examHistory.length === 0 ? (

        <div className="recent-exams-empty">
          <div className="empty-icon">📋</div>
          <h4>No exams generated yet</h4>
          <p>
            Your generated examination papers will appear here.
          </p>
          <button
            type="button"
            className="empty-action-button"
            onClick={() => openPage("generator")}
          >
            Generate Your First Exam →
          </button>
        </div>

      ) : (

        <div className="recent-exams-list">

          {[...examHistory]
          .sort((a, b) => {
            const dateA = new Date(
              a.created_at || a.exam_date
            ).getTime();

            const dateB = new Date(
              b.created_at || b.exam_date
            ).getTime();

            const safeDateA = Number.isFinite(dateA) ? dateA : 0;
            const safeDateB = Number.isFinite(dateB) ? dateB : 0;

            return safeDateB - safeDateA;
          })
          .slice(0, 5)
          .map((exam) => (

            <div className="recent-exam-item" key={exam.id}>

              <div className="recent-exam-icon">📄</div>

              <div className="recent-exam-details">
                <strong>{exam.exam_title}</strong>
               <span>
                {exam.exam_date
                  ? new Date(exam.exam_date).toLocaleDateString()
                  : "Date not available"}
                {" · "}
                {exam.total_marks} Marks
              </span>
              </div>

              <div className="recent-exam-actions">

                <button
                  type="button"
                  onClick={() =>
                    downloadExamPDF(exam.id, "question-paper")
                  }
                >
                  Question Paper
                </button>

                <button
                  type="button"
                  onClick={() =>
                    downloadExamPDF(exam.id, "answer-key")
                  }
                >
                  Answer Key
                </button>

              </div>

            </div>

          ))}

        </div>

      )}

    </div>

  </div>
)}


{/* SYLLABUS MANAGEMENT PAGE */}
{currentView === "syllabus" && (
  <div className="management-page syllabus-page">

    {/* PAGE HEADER */}
    <div className="page-heading">
      <div>
        <span className="page-eyebrow">ACADEMIC CONTENT</span>
        <h1>Syllabus Management</h1>
        <p>
          Upload academic documents, extract topics and organize
          your course content in one place.
        </p>
      </div>

      <button
        type="button"
        className="back-button"
        onClick={() => openPage("dashboard")}
      >
        ← Dashboard
      </button>
    </div>

    {/* SUBJECT SELECTION */}
    <div className="management-card syllabus-subject-card">

      <div className="card-heading">
        <div className="card-icon blue">📚</div>
        <div>
          <h3>Select Subject</h3>
          <p>Choose a subject to manage its syllabus documents.</p>
        </div>
      </div>

      <div className="subject-selector-area">
        {subjectSelector}
      </div>

    </div>

    {/* UPLOAD SYLLABUS */}
    <div className="management-card">

      <div className="card-heading">
        <div className="card-icon purple">📄</div>
        <div>
          <h3>Upload New Syllabus</h3>
          <p>Upload your academic syllabus in PDF format.</p>
        </div>
      </div>

      <div className="upload-area syllabus-upload-area">

        <div className="upload-symbol">↑</div>

        <h3>Upload your syllabus document</h3>

        <p>
          Select a PDF file from your computer to get started.
        </p>

        <label className="file-upload-label">
          <span>📁 Choose PDF File</span>
          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) =>
              setSyllabusFile(e.target.files?.[0] || null)
            }
          />
        </label>

        <div className="selected-file">
          {syllabusFile ? (
            <>
              <span>📄</span>
              <strong>{syllabusFile.name}</strong>
            </>
          ) : (
            "PDF files only"
          )}
        </div>

        <button
          type="button"
          className="primary-button"
          onClick={uploadSyllabus}
          disabled={uploading}
        >
          {uploading ? "Uploading..." : "Upload Syllabus →"}
        </button>

        {uploadMessage && (
          <p className="message-text">{uploadMessage}</p>
        )}

      </div>
    </div>

    {/* UPLOADED SYLLABI */}
    <div className="management-card">

      <div className="card-heading syllabus-list-heading">

        <div className="card-heading-left">
          <div className="card-icon orange">📁</div>
          <div>
            <h3>Uploaded Syllabus</h3>
            <p>Manage your uploaded academic documents.</p>
          </div>
        </div>

        <span className="document-count">
          {syllabi.length} Documents
        </span>

      </div>

      <div className="syllabus-toolbar">
        <div>
          <strong>Document Library</strong>
          <span>Your uploaded syllabus files</span>
        </div>

        <button
          type="button"
          className="secondary-button"
          onClick={fetchSyllabi}
          disabled={loadingSyllabi}
        >
          {loadingSyllabi ? "Loading..." : "↻ Refresh"}
        </button>
      </div>

      <div className="syllabus-list">

        {syllabi.map((syllabus) => (

          <div key={syllabus.id} className="syllabus-item">

            <div className="syllabus-info">

              <div className="file-icon">PDF</div>

              <div className="syllabus-file-details">
                <h4>{syllabus.title}</h4>
                <p>Document ID: #{syllabus.id}</p>
                <span className="document-type">
                  PDF Document
                </span>
              </div>

            </div>

            <div className="syllabus-actions">

              <button
                type="button"
                className="primary-button"
                onClick={() => extractTopics(syllabus.id)}
                disabled={extracting}
              >
                {extracting ? "Extracting..." : "Extract Topics"}
              </button>

              <button
                type="button"
                className="secondary-button"
                onClick={() => fetchTopics(syllabus.id)}
                disabled={loadingTopics}
              >
                View Topics
              </button>

            </div>

          </div>

        ))}

        {!loadingSyllabi &&
          selectedSubjectId &&
          syllabi.length === 0 && (

            <div className="syllabus-empty-state">
              <div>📂</div>
              <h4>No syllabus documents found</h4>
              <p>
                Upload a syllabus PDF to begin managing your
                academic content.
              </p>
            </div>

          )}

      </div>

      {extractMessage && (
        <p className="success-message">{extractMessage}</p>
      )}

    </div>

    {/* EXTRACTED TOPICS */}
    <div className="management-card">

      <div className="card-heading">
        <div className="card-icon green">☷</div>
        <div>
          <h3>Extracted Topics</h3>
          <p>
            Topics identified from your uploaded syllabus documents.
          </p>
        </div>
      </div>

      {topicMessage && (
        <p className="message-text">{topicMessage}</p>
      )}

      {topics.length === 0 ? (

        <div className="syllabus-empty-state">
          <div>📖</div>
          <h4>No extracted topics available</h4>
          <p>
            Upload a syllabus and use Extract Topics to see
            your academic topics here.
          </p>
        </div>

      ) : (

        <div className="topic-grid">
            <p>
            Total topics: {topics.length}
            </p>
            <p>
            Topic 435 found: {topics.some((topic) => topic.id === 435) ? "Yes" : "No"}
            </p>
            <input
            type="text"
            placeholder="Search topic by name or ID..."
            value={topicSearch}
            onChange={(e) => setTopicSearch(e.target.value)}
            />
          
          {topics
            .filter((topic) =>
                topic.name?.toLowerCase().includes(topicSearch.toLowerCase()) ||
                String(topic.id).includes(topicSearch)
            )
            .map((topic) => (

            <div key={topic.id} className="topic-item">

              <span className="topic-label">
                {topic.unit_name || "Chapter"}
              </span>

              <h4>{topic.name}</h4>

              <p className="topic-id">
                Topic ID: #{topic.id}
              </p>

              {topic.description && (
                <p>{topic.description}</p>
              )}

              {topic.subtopics && (
                <div className="topic-subtopics">
                  <strong>Subtopics</strong>
                  <p>{topic.subtopics}</p>
                </div>
              )}

            </div>

          ))}

        </div>

      )}

    </div>

  </div>
)}

    
{/* TOPICS MANAGEMENT PAGE */}
{currentView === "topics" && (
  <div className="management-page topics-page">

    {/* PAGE HEADER */}
    <div className="page-heading">
      <div>
        <span className="page-eyebrow">ACADEMIC CONTENT</span>
        <h1>Topics Management</h1>
        <p>
          Explore syllabus topics and manage questions chapter-wise.
        </p>
      </div>

      <button
        type="button"
        className="back-button"
        onClick={() => openPage("dashboard")}
      >
        ← Dashboard
      </button>
    </div>

    {/* SUBJECT AND SYLLABUS SELECTION */}
    <div className="management-card topics-selection-card">
      <div className="card-heading">
        <div className="card-icon blue">📚</div>

        <div>
          <h3>Select Subject & Syllabus</h3>
          <p>
            Choose a subject and syllabus to explore its extracted topics.
          </p>
        </div>
      </div>

      {subjectSelector}

      <div className="topic-syllabus-selector">
        {syllabusLoader}
      </div>
    </div>

    {/* TOPICS SECTION HEADER */}
    <div className="topics-header">
      <div>
        <span className="page-eyebrow">SYLLABUS CONTENT</span>
        <h2>Extracted Topics</h2>
        <p>Topics extracted from your selected syllabus.</p>
      </div>

      <div className="topic-count">
        <span className="topic-count-number">{topics.length}</span>
        <span>{topics.length === 1 ? "Topic" : "Topics"}</span>
      </div>
    </div>

    {/* TOPICS CONTENT */}
    <div className="management-card topics-content-card">

      {loadingTopics && (
        <div className="topics-loading">
          <div className="topics-loading-spinner" />
          <p>Loading topics...</p>
        </div>
      )}

      {topicMessage && (
        <p className="message-text">{topicMessage}</p>
      )}

      {!loadingTopics && topics.length > 0 && (
        <div className="topic-grid">

          {topics.map((topic, index) => (
            <div key={topic.id} className="topic-item">

              {/* CARD TOP */}
              <div className="topic-card-top">
                <span className="topic-number">
                  TOPIC {String(index + 1).padStart(2, "0")}
                </span>

                <span className="topic-id">
                  ID: {topic.id}
                </span>
              </div>

              {/* UNIT LABEL */}
              <span className="topic-label">
                {topic.unit_name || "Chapter"}
              </span>

              {/* TOPIC DETAILS */}
              <h3>{topic.name}</h3>

              {topic.description ? (
                <p className="topic-description">
                  {topic.description}
                </p>
              ) : (
                <p className="muted-text">
                  No description available.
                </p>
              )}

              {/* SUBTOPICS */}
              {topic.subtopics && (
                <div className="subtopic-box">
                  <strong>Subtopics</strong>
                  <p>{topic.subtopics}</p>
                </div>
              )}

              {/* MANAGE QUESTIONS */}
              <button
                type="button"
                className="primary-button manage-question-button"
                onClick={() => {
                  setSelectedTopicId(topic.id);
                  resetQuestionForm();
                  setCurrentView("questionBank");
                  fetchQuestions(topic.id);
                }}
              >
                Manage Questions
                <span>→</span>
              </button>

            </div>
          ))}

        </div>
      )}

      {/* EMPTY STATE */}
      {!loadingTopics && !topicMessage && topics.length === 0 && (
        <div className="empty-state">
          <div className="empty-state-icon">☷</div>

          <h3>No Topics Available</h3>

          <p>
            Select a subject and syllabus, then click View Topics
            to display extracted topics here.
          </p>
        </div>
      )}

    </div>
  </div>
)}

{/* QUESTION BANK PAGE */}
{currentView === "questionBank" && (
  <div className="management-page question-bank-page">

    {/* PAGE HEADER */}
    <div className="page-heading">
      <div>
        <span className="page-eyebrow">ACADEMIC CONTENT</span>
        <h1>Question Bank</h1>
        <p>
          Create, organize and manage questions for each syllabus topic.
        </p>
      </div>

      <button
        type="button"
        className="back-button"
        onClick={() => openPage("dashboard")}
      >
        ← Dashboard
      </button>
    </div>

    {/* SUBJECT AND SYLLABUS SELECTION */}
    <div className="management-card question-selection-card">
      <div className="card-heading">
        <div className="card-icon blue">📚</div>

        <div>
          <h3>Academic Selection</h3>
          <p>
            Select a subject and syllabus to access its questions.
          </p>
        </div>
      </div>

      {subjectSelector}

      <div className="question-syllabus-loader">
        {syllabusLoader}
      </div>
    </div>

    {/* TOPIC SELECTION */}
    <div className="management-card question-topic-card">
      <div className="card-heading">
        <div className="card-icon purple">☷</div>

        <div>
          <h3>Select Topic</h3>
          <p>
            Choose the topic whose questions you want to manage.
          </p>
        </div>
      </div>

      {topics.length === 0 && (
        <div className="question-topic-empty">
          <span>ⓘ</span>
          <p>
            Load a syllabus and click View Topics first.
          </p>
        </div>
      )}

      {topics.length > 0 && (
        <div className="question-topic-list">
          {topics.map((topic, index) => (
            <label
              key={topic.id}
              className={`question-topic-option ${
                selectedTopicId === topic.id ? "selected" : ""
              }`}
            >
              <input
                type="radio"
                name="questionTopic"
                checked={selectedTopicId === topic.id}
                onChange={() => {
                  resetQuestionForm();
                  fetchQuestions(topic.id);
                }}
              />

              <div className="question-topic-details">
                <strong>{topic.name}</strong>

                <p>
                  {topic.unit_name || "Chapter"} · Topic ID: {topic.id}
                </p>
              </div>

              <span className="question-topic-index">
                {String(index + 1).padStart(2, "0")}
              </span>
            </label>
          ))}
        </div>
      )}
    </div>

    {/* QUESTIONS AND QUESTION FORM */}
    {selectedTopicId !== null && (
      <>

{/* BULK QUESTION ENTRY */}
<div className="csv-upload-section">
  <label>Import Questions from CSV</label>

  <input
    type="file"
    accept=".csv"
    onChange={handleCSVUpload}
  />
    <button
  type="button"
  className="secondary-button"
  onClick={downloadCSVTemplate}
>
  ⬇ Download CSV Template
</button>
  <p>
    Upload a CSV file containing question text, type,
    difficulty, marks, options and answer.
  </p>
</div>
<div className="management-card bulk-question-card">

  <div className="card-heading">
    <div className="card-icon blue">📥</div>

    <div>
      <span className="page-eyebrow">BULK UPLOAD</span>
      <h3>Bulk Question Entry</h3>
      <p>
        Add multiple questions and save them together.
      </p>
    </div>
  </div>

  {bulkQuestions.map((question, index) => (
    <div className="bulk-question-item" key={index}>

      <div className="bulk-question-heading">
        <h4>Question {index + 1}</h4>

        {bulkQuestions.length > 1 && (
          <button
            type="button"
            className="danger-button"
            onClick={() => removeBulkQuestion(index)}
          >
            Remove
          </button>
        )}
      </div>

      <label>Question Text</label>
      <textarea
        value={question.question_text}
        onChange={(e) =>
          updateBulkQuestion(index, "question_text", e.target.value)
        }
        placeholder="Enter question"
        className="bulk-question-input"
      />

      <div className="bulk-question-fields">

        <div>
          <label>Question Type</label>
          <select
            value={question.question_type}
            onChange={(e) =>
              updateBulkQuestion(index, "question_type", e.target.value)
            }
            className="bulk-question-input"
          >
            <option value="MCQ">MCQ</option>
            <option value="SHORT_ANSWER">Short Answer</option>
            <option value="LONG_ANSWER">Long Answer</option>
          </select>
        </div>

        <div>
          <label>Difficulty</label>
          <select
            value={question.difficulty}
            onChange={(e) =>
              updateBulkQuestion(index, "difficulty", e.target.value)
            }
            className="bulk-question-input"
          >
            <option value="Easy">Easy</option>
            <option value="Medium">Medium</option>
            <option value="Hard">Hard</option>
          </select>
        </div>

        <div>
          <label>Marks</label>
          <input
            type="number"
            min="1"
            value={question.marks}
            onChange={(e) =>
              updateBulkQuestion(index, "marks", Number(e.target.value))
            }
            className="bulk-question-input"
          />
        </div>

      </div>

      {question.question_type === "MCQ" && (
        <div className="bulk-options-grid">
          <strong>Four Options</strong>

          {question.options.map((option, optionIndex) => (
            <input
              key={optionIndex}
              type="text"
              value={option}
              placeholder={`Option ${optionIndex + 1}`}
              onChange={(e) =>
                updateBulkOption(index, optionIndex, e.target.value)
              }
              className="bulk-question-input"
            />
          ))}
        </div>
      )}

      <label>Correct Answer / Model Answer</label>
      <textarea
        value={question.answer}
        onChange={(e) =>
          updateBulkQuestion(index, "answer", e.target.value)
        }
        placeholder="Enter correct answer"
        className="bulk-question-input"
      />

    </div>
  ))}

  <div className="bulk-question-actions">
  <button
  type="button"
  className="secondary-button"
  onClick={() => {
  const confirmed = window.confirm(
    "Are you sure you want to clear all entered questions?"
  );

  if (confirmed) {
    setBulkQuestions([createEmptyBulkQuestion()]);
    setBulkQuestionMessage("");
  }
}}
>
  Reset All
</button>
    <button
      type="button"
      className="secondary-button"
      onClick={addBulkQuestion}
    >
      + Add Another Question
    </button>

    <button
      type="button"
      className="primary-button"
      onClick={() => saveBulkQuestions(bulkQuestions)}
      disabled={savingBulkQuestions}
    >
      {savingBulkQuestions
        ? "Saving Questions..."
        : `Submit All ${bulkQuestions.length} Questions`}
    </button>

  </div>

  {bulkQuestionMessage && (
    <p className="message-text">{bulkQuestionMessage}</p>
  )}

</div>

        {/* QUESTIONS LIST */}
        <div className="management-card questions-list-card">

          <div className="card-heading">
            <div className="card-icon green">❓</div>

            <div>
              <span className="page-eyebrow">QUESTION LIBRARY</span>
              <h3>Questions</h3>
              <p>
                Manage the questions available for this topic.
              </p>
            </div>

            <button
              type="button"
              className="primary-button question-refresh-button"
              onClick={() => fetchQuestions(selectedTopicId)}
              disabled={loadingQuestions}
            >
              {loadingQuestions ? "Loading..." : "↻ Refresh"}
            </button>
          </div>

          {/* QUESTION BANK STATISTICS */}
          <div className="question-statistics-grid">

            <div className="question-stat-card total">
              <span>📚</span>
              <div>
                <strong>{totalQuestions}</strong>
                <p>Total Questions</p>
              </div>
            </div>

            <div className="question-stat-card easy">
              <span>🟢</span>
              <div>
                <strong>{easyQuestions}</strong>
                <p>Easy Questions</p>
              </div>
            </div>

            <div className="question-stat-card medium">
              <span>🟡</span>
              <div>
                <strong>{mediumQuestions}</strong>
                <p>Medium Questions</p>
              </div>
            </div>

            <div className="question-stat-card hard">
              <span>🔴</span>
              <div>
                <strong>{hardQuestions}</strong>
                <p>Hard Questions</p>
              </div>
            </div>

          </div>

          {/* QUESTION SEARCH AND FILTERS */}
          <div className="question-filters">

            <input
              type="text"
              placeholder="Search questions..."
              value={questionSearch}
              onChange={(e) => setQuestionSearch(e.target.value)}
              className="question-search-input"
            />

            <select
              value={difficultyFilter}
              onChange={(e) => setDifficultyFilter(e.target.value)}
              className="question-filter-select"
            >
              <option value="ALL">All Difficulties</option>
              <option value="EASY">Easy</option>
              <option value="MEDIUM">Medium</option>
              <option value="HARD">Hard</option>
            </select>

            <select
              value={questionTypeFilter}
              onChange={(e) => setQuestionTypeFilter(e.target.value)}
              className="question-filter-select"
            >
              <option value="ALL">All Question Types</option>
              {[...new Set(questions.map((q) => q.question_type))].map((type) => (
                <option key={type} value={type}>
                  {type.replaceAll("_", " ")}
                </option>
              ))}
            </select>

          </div>

          <p className="question-result-count">
            Showing {filteredQuestions.length} of {questions.length} questions
          </p>

          {questionListMessage && (
            <p className="message-text">{questionListMessage}</p>
          )}

          {/* QUESTION CARDS */}
          <div className="question-list">

            {filteredQuestions.map((question, index) => (
              <div key={question.id} className="question-card">

                {/* QUESTION HEADER */}
                <div className="question-top">
                  <span className="question-number">
                    QUESTION {String(index + 1).padStart(2, "0")}
                  </span>

                  <span className="question-id">
                    ID: {question.id}
                  </span>
                </div>

                {/* QUESTION TEXT */}
                <h3 className="question-card-text">
                  {question.question_text}
                </h3>

                {/* QUESTION METADATA */}
                <div className="question-meta">

                  <span className="question-type-badge">
                    {question.question_type}
                  </span>

                  <span
                    className={`difficulty-badge ${question.difficulty.toLowerCase()}`}
                  >
                    {question.difficulty}
                  </span>

                  <span className="question-marks-badge">
                    {question.marks} Marks
                  </span>

                </div>

                {/* OPTIONS */}
                {question.options && question.options.length > 0 && (
                  <div className="question-options">
                    <strong>Answer Options</strong>

                    <div className="question-option-list">
                      {question.options.map((option, optionIndex) => (
                        <div
                          key={optionIndex}
                          className="question-option-item"
                        >
                          <span className="option-letter">
                            {String.fromCharCode(65 + optionIndex)}
                          </span>

                          <p>{option}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* CORRECT ANSWER */}
                <div className="question-answer">
                  <div className="answer-heading">
                    <span>✓</span>
                    <strong>Correct Answer</strong>
                  </div>

                  <p>{question.answer || "Not provided"}</p>
                </div>

                {/* ACTION BUTTONS */}
                <div className="question-actions">

                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() => editQuestion(question)}
                  >
                    ✎ Edit Question
                  </button>

                  <button
                    type="button"
                    className="danger-button"
                    onClick={() => deleteQuestion(question.id)}
                  >
                    Delete Question
                  </button>

                </div>

              </div>
            ))}

          </div>

          {/* EMPTY STATE */}
          {!loadingQuestions &&
            questions.length === 0 &&
            !questionListMessage && (
              <div className="empty-state">
                <div className="empty-state-icon">❓</div>

                <h3>No Questions Found</h3>

                <p>
                  This topic does not have any questions yet.
                  Add your first question using the form below.
                </p>
              </div>
            )}

        </div>

        {/* ADD / EDIT QUESTION FORM */}
        <div className="management-card question-form-card" ref={questionFormRef}>

          <div className="card-heading">
            <div className="card-icon green">✎</div>

            <div>
              <span className="page-eyebrow">QUESTION EDITOR</span>
              <h3>Add or Edit Question</h3>
              <p>
                Create a new question or update an existing one.
              </p>
            </div>
          </div>

          {questionForm}

        </div>

      </>
    )}

  </div>
)}


{/* EXAM HISTORY PAGE */}
{currentView === "examHistory" && (
  <div className="management-page exam-history-page">

    {/* PAGE HEADER */}
    <div className="page-heading">
      <div>
        <span className="page-eyebrow">EXAMINATION RECORDS</span>
        <h1>Exam History</h1>
        <p>
          Access, review and download your previously generated
          examination papers and answer keys.
        </p>
      </div>

      <button
        type="button"
        className="back-button"
        onClick={() => openPage("dashboard")}
      >
        ← Dashboard
      </button>
    </div>

    {/* EXAM HISTORY CARD */}
    <div className="management-card history-main-card">

      <div className="card-heading">
        <div className="card-icon blue">📜</div>

        <div>
          <span className="page-eyebrow">ARCHIVE</span>
          <h3>Generated Examination Papers</h3>
          <p>
            All your previously generated examination records.
          </p>
        </div>

        <button
          type="button"
          className="history-refresh-button"
          onClick={fetchExamHistory}
          disabled={loadingHistory}
        >
          {loadingHistory ? "Refreshing..." : "↻ Refresh"}
        </button>
      </div>

      {/* LOADING STATE */}
      {loadingHistory ? (
        <div className="history-empty-state">
          <div className="history-state-icon">⏳</div>
          <h3>Loading Examination Records</h3>
          <p>Please wait while we retrieve your exam history.</p>
        </div>

      ) : historyError ? (

        /* ERROR STATE */
        <div className="history-empty-state history-error-state">
          <div className="history-state-icon">⚠️</div>
          <h3>Unable to Load Exam History</h3>
          <p>{historyError}</p>

          <button
            type="button"
            className="primary-button"
            onClick={fetchExamHistory}
          >
            Try Again
          </button>
        </div>

      ) : examHistory.length === 0 ? (

        /* EMPTY STATE */
        <div className="history-empty-state">
          <div className="history-state-icon">📂</div>
          <h3>No Exam History Available</h3>
          <p>
            You haven't generated any examination papers yet.
            Your generated papers will appear here.
          </p>

          <button
            type="button"
            className="history-create-button"
            onClick={() => openPage("generator")}
          >
            <span>🤖</span>
            <div>
              <strong>Open AI Exam Generator</strong>
              <small>Create your first examination paper</small>
            </div>
            <span className="history-arrow">→</span>
          </button>
        </div>

      ) : (

        /* EXAM HISTORY TABLE */
        <>
        {/* EXAM HISTORY FILTERS */}
<div className="history-filters">

  <div className="history-search-box">
    <span>🔍</span>
    <input
      type="text"
      placeholder="Search examinations..."
      value={historySearch}
      onChange={(e) => setHistorySearch(e.target.value)}
    />
  </div>

  <select
    value={historySubject}
    onChange={(e) => setHistorySubject(e.target.value)}
  >
    <option value="all">All Subjects</option>

    {subjects.map((subject) => (
      <option key={subject.id} value={String(subject.id)}>
        {subject.name}
      </option>
    ))}
  </select>

  <select
    value={historySort}
    onChange={(e) => setHistorySort(e.target.value)}
  >
    <option value="newest">Newest First</option>
    <option value="oldest">Oldest First</option>
  </select>

</div>
          <div className="history-record-summary">
            <div>
              <span>Total Examinations</span>
              <strong>{examHistory.length}</strong>
            </div>

            <div>
              <span>Available Downloads</span>
              <strong>{examHistory.length * 2}</strong>
            </div>
          </div>

          <div className="history-table-wrapper">
            <table className="data-table history-table">
              <thead>
                <tr>
                  <th>Examination</th>
                  <th>Exam Date</th>
                  <th>Duration</th>
                  <th>Total Marks</th>
                  <th>Created At</th>
                  <th>Downloads</th>
                </tr>
              </thead>


<tbody>
  {filteredExamHistory.length === 0 ? (
    <tr>
      <td colSpan={6}>
        <div className="history-empty-state">
          <div className="history-state-icon">🔍</div>

          <h3>No Matching Examinations</h3>

          <p>
            No examination records match your search or selected subject.
            Try changing your filters.
          </p>

          <button
            type="button"
            className="primary-button"
            onClick={() => {
              setHistorySearch("");
              setHistorySubject("all");
              setHistorySort("newest");
            }}
          >
            Clear Filters
          </button>
        </div>
      </td>
    </tr>
  ) : (
    filteredExamHistory.map((exam) => (
      <tr key={exam.id}>
        <td>
          <div className="history-exam-title">
            <div className="history-exam-icon">📄</div>

            <div>
              <strong>{exam.exam_title}</strong>
              <small>Exam ID: #{exam.id}</small>
            </div>
          </div>
        </td>

        <td>{exam.exam_date || "—"}</td>

        <td>{exam.duration || "—"}</td>

        <td>
          <span className="history-marks-badge">
            {exam.total_marks} Marks
          </span>
        </td>

        <td>
          {exam.created_at
            ? new Date(exam.created_at).toLocaleDateString()
            : "—"}
        </td>

        <td>
          <div className="history-download-actions">
            <button
              type="button"
              className="history-download-button question-download"
              disabled={
                downloadingFile === `${exam.id}-question-paper`
              }
              onClick={() =>
                downloadExamPDF(exam.id, "question-paper")
              }
            >
              {downloadingFile === `${exam.id}-question-paper`
                ? "Downloading..."
                : "📄 Question Paper"}
            </button>

            <button
              type="button"
              className="history-download-button answer-download"
              disabled={
                downloadingFile === `${exam.id}-answer-key`
              }
              onClick={() =>
                downloadExamPDF(exam.id, "answer-key")
              }
            >
              {downloadingFile === `${exam.id}-answer-key`
                ? "Downloading..."
                : "📝 Answer Key"}
            </button>
          </div>
        </td>
      </tr>
    ))
  )}
</tbody>
             
            </table>
          </div>
        </>
      )}

    </div>
  </div>
)}


{/* EXAM GENERATOR PAGE */}
{currentView === "generator" && (
  <div className="management-page exam-generator-page">

    {/* PAGE HEADER */}
    <div className="page-heading">
      <div>
        <span className="page-eyebrow">INTELLIGENT EXAMINATION SYSTEM</span>
        <h1>AI Exam Generator</h1>
        <p>
          Generate balanced question papers using your question bank
          and AI-powered difficulty prediction.
        </p>
      </div>

      <button
        type="button"
        className="back-button"
        onClick={() => openPage("dashboard")}
      >
        ← Dashboard
      </button>
    </div>

    {/* ACADEMIC SELECTION */}
    <div className="management-card generator-section">
      <div className="card-heading">
        <div className="card-icon blue">📚</div>

        <div>
          <span className="page-eyebrow">STEP 01</span>
          <h3>Academic Selection</h3>
          <p>Select the subject and syllabus for your examination.</p>
        </div>
      </div>

      {subjectSelector}

      <div className="generator-syllabus-loader">
        {syllabusLoader}
      </div>

      <div className="generator-selected-syllabus">
        <span>Selected Syllabus ID</span>
        <strong>{selectedSyllabusId ?? "Not selected"}</strong>
      </div>
    </div>

    {/* EXAM DETAILS */}
    <div className="management-card generator-section">
      <div className="card-heading">
        <div className="card-icon purple">📝</div>

        <div>
          <span className="page-eyebrow">STEP 02</span>
          <h3>Examination Details</h3>
          <p>Configure the basic information for your question paper.</p>
        </div>
      </div>

      <div className="generator-form-grid">

        <div className="generator-field generator-field-full">
          <label>Exam Title</label>
          <input
            value={examTitle}
            onChange={(e) => setExamTitle(e.target.value)}
            placeholder="e.g. Mid Semester Examination"
          />
        </div>

        <div className="generator-field">
          <label>Exam Date</label>
          <input
            type="date"
            value={examDate}
            onChange={(e) => setExamDate(e.target.value)}
          />
        </div>

        <div className="generator-field">
          <label>Examination Duration</label>
          <select
            value={duration}
            onChange={(e) => setDuration(e.target.value)}
          >
            <option value="1 Hour">1 Hour</option>
            <option value="2 Hours">2 Hours</option>
            <option value="3 Hours">3 Hours</option>
          </select>
        </div>

        <div className="generator-field">
          <label>Total Marks</label>
          <input
            type="number"
            min="1"
            value={totalMarks}
            onChange={(e) => setTotalMarks(e.target.value)}
            placeholder="Enter total marks"
          />
        </div>

      </div>
    </div>

    {/* TOPIC SELECTION */}
    <div className="management-card generator-section">
      <div className="card-heading">
        <div className="card-icon orange">☷</div>

        <div>
          <span className="page-eyebrow">STEP 03</span>
          <h3>Select Examination Topics</h3>
          <p>
            Choose the syllabus topics that should appear in your paper.
          </p>
        </div>
      </div>

      {topics.length === 0 && (
        <div className="generator-empty-message">
          <span>ⓘ</span>
          <p>
            Load a syllabus and click View Topics first.
          </p>
        </div>
      )}

      {topics.length > 0 && (
        <div className="generator-topic-grid">
          {topics.map((topic, index) => (
            <label
              key={topic.id}
              className={`generator-topic-option ${
                selectedTopicIds.includes(topic.id) ? "selected" : ""
              }`}
            >
              <input
                type="checkbox"
                checked={selectedTopicIds.includes(topic.id)}
                onChange={() => handleTopicSelection(topic.id)}
              />

              <div className="generator-topic-details">
                <strong>{topic.name}</strong>
                <p>{topic.unit_name || "Chapter"}</p>
              </div>

              <span className="generator-topic-number">
                {String(index + 1).padStart(2, "0")}
              </span>
            </label>
          ))}
        </div>
      )}

      <div className="generator-selection-footer">
        <span>Selected Topics</span>
        <strong>{selectedTopicIds.length} / {topics.length}</strong>
      </div>
    </div>

    {/* DIFFICULTY DISTRIBUTION */}
    <div className="management-card generator-section">
      <div className="card-heading">
        <div className="card-icon purple">📊</div>

        <div>
          <span className="page-eyebrow">STEP 04</span>
          <h3>Difficulty Distribution</h3>
          <p>
            Define the percentage of questions at each difficulty level.
          </p>
        </div>
      </div>

      <div className="generator-form-grid">

        <div className="generator-field">
          <label>
            <span className="difficulty-dot easy-dot" />
            Easy (%)
          </label>
          <input
            type="number"
            min="0"
            max="100"
            value={easyPercentage}
            onChange={(e) => setEasyPercentage(e.target.value)}
          />
        </div>

        <div className="generator-field">
          <label>
            <span className="difficulty-dot medium-dot" />
            Medium (%)
          </label>
          <input
            type="number"
            min="0"
            max="100"
            value={mediumPercentage}
            onChange={(e) => setMediumPercentage(e.target.value)}
          />
        </div>

        <div className="generator-field">
          <label>
            <span className="difficulty-dot hard-dot" />
            Hard (%)
          </label>
          <input
            type="number"
            min="0"
            max="100"
            value={hardPercentage}
            onChange={(e) => setHardPercentage(e.target.value)}
          />
        </div>

      </div>

      <div className="distribution-summary">
        <div>
          <span>Difficulty Distribution Total</span>
          <strong>
            {Number(easyPercentage) +
              Number(mediumPercentage) +
              Number(hardPercentage)}%
          </strong>
        </div>

        <div className="distribution-visual">
          <div className="distribution-visual-item easy-visual">
            <span>Easy</span>
            <strong>{easyPercentage}%</strong>
          </div>

          <div className="distribution-visual-item medium-visual">
            <span>Medium</span>
            <strong>{mediumPercentage}%</strong>
          </div>

          <div className="distribution-visual-item hard-visual">
            <span>Hard</span>
            <strong>{hardPercentage}%</strong>
          </div>
        </div>
      </div>
    </div>

    {/* SECTION-WISE MARKS */}
    <div className="management-card generator-section">
      <div className="card-heading">
        <div className="card-icon green">📋</div>

        <div>
          <span className="page-eyebrow">STEP 05</span>
          <h3>Section-wise Marks</h3>
          <p>
            Configure the marks allocated to each question type.
          </p>
        </div>
      </div>

      <div className="generator-form-grid">

        <div className="generator-field">
          <label>MCQ Marks</label>
          <input
            type="number"
            min="0"
            value={mcqMarks}
            onChange={(e) => setMcqMarks(e.target.value)}
          />
        </div>

        <div className="generator-field">
          <label>Short Answer Marks</label>
          <input
            type="number"
            min="0"
            value={shortMarks}
            onChange={(e) => setShortMarks(e.target.value)}
          />
        </div>

        <div className="generator-field">
          <label>Long Answer Marks</label>
          <input
            type="number"
            min="0"
            value={longMarks}
            onChange={(e) => setLongMarks(e.target.value)}
          />
        </div>

      </div>

      <div className="marks-summary">
        <div className="marks-summary-item">
          <span>Section Total</span>
          <h2>
            {Number(mcqMarks) +
              Number(shortMarks) +
              Number(longMarks)}
          </h2>
        </div>

        <div className="marks-summary-item">
          <span>Required Total Marks</span>
          <h2>{totalMarks || 0}</h2>
        </div>

        <div className="marks-summary-item">
          <span>Selected Topics</span>
          <h2>{selectedTopicIds.length}</h2>
        </div>
      </div>
    </div>

    {/* GENERATION ACTIONS */}
    <div className="management-card generator-final-card">

      <div className="card-heading">
        <div className="card-icon green">🚀</div>

        <div>
          <span className="page-eyebrow">FINAL STEP</span>
          <h3>Generate Examination</h3>
          <p>
            Generate your question paper and its corresponding answer key.
          </p>
        </div>
      </div>

      {generatorMessage && (
        <p className="message-text">{generatorMessage}</p>
      )}

      <div className="generate-actions">
  <button
    type="button"
    className="generate-paper-button"
    onClick={generateQuestionPaper}
    disabled={generatingPaper || generatingAnswerKey}
  >
    {generatingPaper || generatingAnswerKey
      ? "Generating Complete Exam..."
      : "📦 Generate Complete Exam (ZIP)"}
  </button>
</div>

      <p className="generator-footer-note">
        Please verify your examination details, topic selection,
        difficulty distribution and marks before generating.
      </p>

    </div>
    
   </div>
)}


    </main>
  </div>
);
}
export default App;
