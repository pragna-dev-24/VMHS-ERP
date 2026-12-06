
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  LayoutDashboard, Users, GraduationCap, UserRound, CalendarCheck,
  Wallet, BookOpen, ClipboardList, Bell, Settings, Search, Menu,
  Plus, TrendingUp, School, ChevronDown, LogOut, Pencil, Trash2,
  RefreshCw, X, LoaderCircle, AlertCircle, CheckCircle, FileText,
} from "lucide-react";
import api, {
  login,
  logout as logoutUser,
  getErrorMessage,
  getCurrentUser,
} from "./api";

const modules = [
  {
    key: "students", title: "Students", endpoint: "students/",
    icon: GraduationCap,
    fields: [
      { name: "admission_number", label: "Admission Number", required: true },
      { name: "first_name", label: "First Name", required: true },
      { name: "last_name", label: "Last Name" },
      { name: "date_of_birth", label: "Date of Birth", type: "date" },
      { name: "gender", label: "Gender", type: "select", options: ["Male", "Female", "Other"] },
      { name: "email", label: "Email", type: "email" },
      { name: "phone", label: "Phone" },
      { name: "address", label: "Address", type: "textarea" },
      { name: "parent", label: "Parent", type: "relation", source: "parents", nullable: true },
      { name: "academic_year", label: "Academic Year", type: "relation", source: "academic-years", required: true },
      { name: "school_class", label: "Class", type: "relation", source: "classes", required: true },
      { name: "section", label: "Section", type: "relation", source: "sections", nullable: true },
      { name: "admission_date", label: "Admission Date", type: "date", required: true },
      { name: "is_active", label: "Active Student", type: "boolean" },
    ],
    columns: ["admission_number", "first_name", "last_name", "school_class_name", "section_name", "is_active"],
  },
  {
    key: "teachers", title: "Teachers", endpoint: "teachers/",
    icon: Users,
    fields: [
      { name: "employee_id", label: "Employee ID", required: true },
      { name: "portal_password", label: "Login Password", type: "password" },
      { name: "first_name", label: "First Name", required: true },
      { name: "last_name", label: "Last Name" },
      { name: "email", label: "Email", type: "email" },
      { name: "phone", label: "Phone" },
      { name: "qualification", label: "Qualification" },
      { name: "joining_date", label: "Joining Date", type: "date" },
      { name: "is_active", label: "Active Teacher", type: "boolean" },
    ],
    columns: ["employee_id", "first_name", "last_name", "email", "phone", "has_login", "is_active"],
  },

  {
  key: "teacher-assignments",
  title: "Teacher Assignments",
  endpoint: "teacher-assignments/",
  icon: Users,
  fields: [
    {
      name: "teacher",
      label: "Teacher",
      type: "relation",
      source: "teachers",
      required: true,
    },
    {
      name: "academic_year",
      label: "Academic Year",
      type: "relation",
      source: "academic-years",
      required: true,
    },
    {
      name: "school_class",
      label: "Class",
      type: "relation",
      source: "classes",
      required: true,
    },
    {
      name: "section",
      label: "Section",
      type: "relation",
      source: "sections",
      required: true,
    },
    {
      name: "subject",
      label: "Subject",
      type: "relation",
      source: "subjects",
      required: true,
    },
    {
      name: "is_class_teacher",
      label: "Class Teacher",
      type: "boolean",
    },
  ],
  columns: [
    "teacher_name",
    "academic_year_name",
    "class_name",
    "section_name",
    "subject_name",
    "is_class_teacher",
  ],
},
  {
    key: "parents", title: "Parents", endpoint: "parents/",
    icon: UserRound,
    fields: [
      { name: "first_name", label: "First Name", required: true },
      { name: "last_name", label: "Last Name" },
      { name: "phone", label: "Phone", required: true },
      { name: "email", label: "Email", type: "email" },
      { name: "address", label: "Address", type: "textarea" },
    ],
    columns: ["first_name", "last_name", "phone", "email"],
  },
  {
    key: "classes", title: "Classes", endpoint: "classes/",
    icon: School,
    fields: [{ name: "name", label: "Class Name", required: true }],
    columns: ["name"],
  },
  {
    key: "sections", title: "Sections", endpoint: "sections/",
    icon: BookOpen,
    fields: [
      { name: "school_class", label: "Class", type: "relation", source: "classes", required: true },
      { name: "name", label: "Section Name", required: true },
    ],
    columns: ["school_class_name", "name"],
  },
  {
    key: "academic-years", title: "Academic Years", endpoint: "academic-years/",
    icon: CalendarCheck,
    fields: [
      { name: "name", label: "Academic Year", required: true },
      { name: "start_date", label: "Start Date", type: "date", required: true },
      { name: "end_date", label: "End Date", type: "date", required: true },
      { name: "is_current", label: "Current Academic Year", type: "boolean" },
    ],
    columns: ["name", "start_date", "end_date", "is_current"],
  },
  {
    key: "subjects", title: "Subjects", endpoint: "subjects/",
    icon: BookOpen,
    fields: [
      { name: "name", label: "Subject Name", required: true },
      { name: "code", label: "Subject Code", required: true },
      { name: "teachers", label: "Teachers", type: "multi-relation", source: "teachers" },
    ],
    columns: ["name", "code", "teacher_names"],
  },
  {
    key: "attendance", title: "Attendance", endpoint: "attendance/",
    icon: CalendarCheck,
    fields: [
      { name: "student", label: "Student", type: "relation", source: "students", required: true },
      { name: "date", label: "Date", type: "date", required: true },
      { name: "status", label: "Status", type: "select", options: ["Present", "Absent", "Late", "Leave"], required: true },
      { name: "remarks", label: "Remarks" },
    ],
    columns: ["admission_number", "student_name", "date", "status", "remarks"],
  },
  {
    key: "fee-structures", title: "Fee Structures", endpoint: "fee-structures/",
    icon: Wallet,
    fields: [
      { name: "school_class", label: "Class", type: "relation", source: "classes", required: true },
      { name: "academic_year", label: "Academic Year", type: "relation", source: "academic-years", required: true },
      { name: "fee_type", label: "Fee Type", type: "select", options: ["Tuition", "Transport", "Examination", "Other"], required: true },
      { name: "amount", label: "Amount", type: "number", required: true },
      { name: "due_date", label: "Due Date", type: "date" },
    ],
    columns: ["school_class_name", "academic_year_name", "fee_type", "amount", "due_date"],
  },
  {
    key: "payments", title: "Payments", endpoint: "payments/",
    icon: Wallet,
    fields: [
      { name: "student", label: "Student", type: "relation", source: "students", required: true },
      { name: "fee_structure", label: "Fee Structure", type: "relation", source: "fee-structures", required: true },
      { name: "amount_paid", label: "Amount Paid", type: "number", required: true },
      { name: "payment_date", label: "Payment Date", type: "date", required: true },
      { name: "payment_method", label: "Payment Method", type: "select", options: ["Cash", "UPI", "Card", "Bank Transfer"], required: true },
      { name: "receipt_number", label: "Receipt Number", required: true },
    ],
    columns: ["receipt_number", "admission_number", "student_name", "fee_type", "amount_paid", "payment_date", "payment_method"],
  },
  {
    key: "exams", title: "Examinations", endpoint: "exams/",
    icon: ClipboardList,
    fields: [
      { name: "name", label: "Exam Name", required: true },
      { name: "academic_year", label: "Academic Year", type: "relation", source: "academic-years", required: true },
      { name: "school_class", label: "Class", type: "relation", source: "classes", required: true },
      { name: "subject", label: "Subject", type: "relation", source: "subjects", required: true },
      { name: "exam_date", label: "Exam Date", type: "date", required: true },
      { name: "max_marks", label: "Maximum Marks", type: "number", required: true },
    ],
    columns: ["name", "academic_year_name", "school_class_name", "subject_name", "exam_date", "max_marks"],
  },
  {
    key: "results", title: "Results", endpoint: "results/",
    icon: ClipboardList,
    fields: [
      { name: "exam", label: "Examination", type: "relation", source: "exams", required: true },
      { name: "student", label: "Student", type: "relation", source: "students", required: true },
      { name: "marks_obtained", label: "Marks Obtained", type: "number", required: true },
      { name: "grade", label: "Grade" },
      { name: "remarks", label: "Remarks" },
    ],
    columns: ["exam_name", "admission_number", "student_name", "marks_obtained", "max_marks", "grade", "remarks"],
  },
  {
    key: "notices", title: "Notices", endpoint: "notices/",
    icon: Bell,
    fields: [
      { name: "title", label: "Title", required: true },
      { name: "message", label: "Message", type: "textarea", required: true },
      { name: "audience", label: "Audience", type: "select", options: ["All", "Students", "Teachers", "Parents"] },
      { name: "is_active", label: "Active Notice", type: "boolean" },
    ],
    columns: ["title", "audience", "published_date", "is_active"],
  },
];

const pageModules = [
  { key: "students", title: "Students", icon: GraduationCap },
  { key: "teachers", title: "Teachers", icon: Users },
  { key: "teacher-assignments", title: "Teacher Assignments", icon: Users },
  { key: "parents", title: "Parents", icon: UserRound },
  { key: "classes", title: "Classes", icon: School },
  { key: "academic-years", title: "Academic Years", icon: CalendarCheck },
  { key: "subjects", title: "Subjects", icon: BookOpen },
  { key: "attendance", title: "Attendance", icon: CalendarCheck },
  { key: "payments", title: "Payments", icon: Wallet },
  { key: "results", title: "Results", icon: ClipboardList },
  { key: "notices", title: "Notices", icon: Bell },
];

const PAGE_MODULES = {
  students: ["students"],
  teachers: ["teachers"],
  "teacher-assignments": ["teacher-assignments"],
  parents: ["parents"],
  classes: ["classes", "sections"],
  "academic-years": ["academic-years"],
  subjects: ["subjects"],
  attendance: ["attendance"],
  payments: ["fee-structures", "payments"],
  results: ["results"],
  notices: ["exams", "notices"],
};

const navItems = [
  { key: "dashboard", title: "Dashboard", icon: LayoutDashboard },
  ...pageModules,
];

const ROLE_ACCESS = {
  Admin: [
    "dashboard", "students", "teachers", "teacher-assignments",
    "parents", "classes", "academic-years", "subjects",
    "attendance", "payments", "results", "notices",
  ],

  Principal: [
    "dashboard", "students", "teachers", "teacher-assignments",
    "parents", "classes", "academic-years", "subjects",
    "attendance", "payments", "results", "notices",
  ],

  Teacher: [
    "dashboard", "students", "classes", "subjects",
    "attendance", "results", "notices",
  ],

  Accountant: [
    "dashboard", "students", "parents", "classes",
    "academic-years", "payments", "notices",
  ],

  Receptionist: [
    "dashboard", "students", "teachers", "parents",
    "classes", "academic-years",
  ],
};

const WRITE_ACCESS = {
  Admin: {
    "*": ["add", "change", "delete"],
  },

  Principal: {
    "teacher-assignments": ["add", "change"],
    attendance: ["add", "change"],
    results: ["add", "change"],
    notices: ["add", "change"],
  },

  Teacher: {
    attendance: ["add", "change"],
    results: ["add", "change"],
  },

  Accountant: {
    "fee-structures": ["add", "change"],
    payments: ["add", "change"],
  },

  Receptionist: {
    students: ["add", "change"],
    parents: ["add", "change"],
  },
};

function canDo(role, moduleKey, action) {
  const permissions = WRITE_ACCESS[role] || {};

  return (
    permissions["*"]?.includes(action) ||
    permissions[moduleKey]?.includes(action) ||
    false
  );
}

function getRows(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.results)) return data.results;
  return [];
}

function displayValue(value) {
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (Array.isArray(value)) return value.join(", ") || "—";
  if (typeof value === "object") return value.name || value.id || "—";
  return String(value);
}

function getRecordLabel(record, source) {
  if (!record) return "";

  switch (source) {
    case "students":
      return `${record.admission_number} - ${record.first_name} ${record.last_name || ""}`.trim();
    case "teachers":
      return `${record.employee_id} - ${record.first_name} ${record.last_name || ""}`.trim();
    case "parents":
      return `${record.first_name} ${record.last_name || ""} - ${record.phone}`.trim();
    case "classes":
      return record.name;
    case "sections":
      return `${record.school_class_name || record.school_class} - ${record.name}`;
    case "academic-years":
      return record.name;
    case "subjects":
      return `${record.name} (${record.code})`;
    case "fee-structures":
      return `${record.school_class_name || record.school_class} - ${record.fee_type} - ${record.amount}`;
    case "exams":
      return `${record.name} - ${record.subject_name || record.subject}`;
    default:
      return record.name || record.title || record.id;
  }
}


function LoginScreen({ onLogin }) {
  const [loginType, setLoginType] = useState("staff");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      await login(username.trim(), password);
      onLogin();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  function changeLoginType(type) {
    setLoginType(type);
    setUsername("");
    setPassword("");
    setError("");
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={submit}>
        <div className="login-logo">
          <School size={32} />
        </div>

        <h1>VMHS ERP</h1>
        <p>School Management System</p>

        <div className="login-type-selector">
          <button
            type="button"
            className={loginType === "staff" ? "login-type-button active" : "login-type-button"}
            onClick={() => changeLoginType("staff")}
          >
            Staff / Admin
          </button>

          <button
            type="button"
            className={loginType === "student" ? "login-type-button active" : "login-type-button"}
            onClick={() => changeLoginType("student")}
          >
            Student / Parent
          </button>
        </div>

        {error && (
          <div className="error-message">
            <AlertCircle size={17} />
            {error}
          </div>
        )}

        <label>
          {loginType === "staff"
            ? "Username"
            : "Student Admission Number"}
        </label>

        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder={
            loginType === "staff"
              ? "Enter your username"
              : "Enter your admission number"
          }
          autoComplete="username"
          required
        />

        <label>Password</label>

        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Enter your password"
          autoComplete="current-password"
          required
        />

        <button
          className="primary-button login-button"
          disabled={loading}
        >
          {loading ? (
            <LoaderCircle className="spin" size={18} />
          ) : (
            "Login"
          )}
        </button>
      </form>
    </div>
  );
}

function StatCard({ title, value, icon: Icon, note }) {
  return (
    <div className="stat-card">
      <div className="stat-card-top">
        <span>{title}</span>
        <div className="stat-icon"><Icon size={21} /></div>
      </div>
      <strong>{value}</strong>
      <small>{note}</small>
    </div>
  );
}

function Dashboard({ onNavigate, role }) {
  const [data, setData] = useState({
    students: [], teachers: [], classes: [], attendance: [],
    payments: [], notices: [], exams: [],
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const roleEndpoints = {
  Admin: ["students", "teachers", "classes", "attendance", "payments", "notices", "exams"],
  Principal: ["students", "teachers", "classes", "attendance", "payments", "notices", "exams"],
  Teacher: ["students", "classes", "attendance", "notices", "exams"],
  Accountant: ["students", "classes", "payments"],
  Receptionist: ["students", "teachers", "classes"],
};

const keys = roleEndpoints[role] || ["students", "classes"];

const responses = await Promise.all(
  keys.map((key) => api.get(`${key}/`))
);

const result = {
  students: [],
  teachers: [],
  classes: [],
  attendance: [],
  payments: [],
  notices: [],
  exams: [],
};

keys.forEach((key, index) => {
  result[key] = getRows(responses[index].data);
});

      setData(result);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [role]);

  useEffect(() => {
    const timer = setTimeout(loadDashboard, 0);
    return () => clearTimeout(timer);
  }, [loadDashboard]);

  const today = new Date().toLocaleDateString("en-CA");
  const presentToday = data.attendance.filter(
    (item) => item.date === today && item.status === "Present"
  ).length;
  const collection = data.payments.reduce(
    (total, item) => total + Number(item.amount_paid || 0), 0
  );

  return (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <h1>Dashboard</h1>
          <p>Welcome to VMHS School Management System.</p>
        </div>
        <button className="secondary-button" onClick={loadDashboard}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && <div className="error-message"><AlertCircle size={17} />{error}</div>}

      {loading ? (
        <div className="loading-state"><LoaderCircle className="spin" /> Loading dashboard...</div>
      ) : (
        <>
          <div className="stats-grid">
            <StatCard title="Total Students" value={data.students.length} icon={GraduationCap} note="Registered students" />
            <StatCard title="Total Teachers" value={data.teachers.length} icon={Users} note="Registered teachers" />
            <StatCard title="Total Classes" value={data.classes.length} icon={School} note="Classes configured" />
            <StatCard title="Present Today" value={presentToday} icon={CalendarCheck} note={`Attendance records for ${today}`} />
            <StatCard title="Fee Collection" value={`₹${collection.toLocaleString("en-IN")}`} icon={Wallet} note="Total recorded payments" />
            <StatCard title="Examinations" value={data.exams.length} icon={ClipboardList} note="Exams created" />
          </div>

          <div className="dashboard-grid">
            <section className="content-card">
              <div className="card-heading">
                <h2>Recent Students</h2>
                <button className="text-button" onClick={() => onNavigate("students")}>View all</button>
              </div>
              {data.students.length === 0 ? (
                <p className="empty-state">No students found. Add your first student.</p>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr><th>Admission No.</th><th>Name</th><th>Class</th><th>Status</th></tr>
                    </thead>
                    <tbody>
                      {data.students.slice(-5).reverse().map((student) => (
                        <tr key={student.id}>
                          <td>{student.admission_number}</td>
                          <td>{student.first_name} {student.last_name}</td>
                          <td>{student.school_class_name || student.school_class}</td>
                          <td><span className={`status-pill ${student.is_active ? "active" : "inactive"}`}>{student.is_active ? "Active" : "Inactive"}</span></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            <section className="content-card">
              <div className="card-heading"><h2>Quick Summary</h2><TrendingUp size={20} /></div>
              <div className="summary-row"><span>Attendance records</span><strong>{data.attendance.length}</strong></div>
              <div className="summary-row"><span>Payment transactions</span><strong>{data.payments.length}</strong></div>
              <div className="summary-row"><span>Active notices</span><strong>{data.notices.filter((n) => n.is_active).length}</strong></div>
              <div className="summary-row"><span>Examinations</span><strong>{data.exams.length}</strong></div>
              <button className="primary-button full-button" onClick={() => onNavigate("students")}>
                <Plus size={17} /> Manage Students
              </button>
            </section>
          </div>
        </>
      )}
    </div>
  );
}


function StudentDashboard({ activePage }) {
  const [profile, setProfile] = useState(null);
  const [attendance, setAttendance] = useState([]);
  const [payments, setPayments] = useState([]);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadStudentData = useCallback(async () => {
    const endpoints = [
      { key: "profile", url: "student-portal/profile/" },
      { key: "attendance", url: "student-portal/attendance/" },
      { key: "payments", url: "student-portal/payments/" },
      { key: "results", url: "student-portal/results/" },
    ];

    try {
      const responses = await Promise.allSettled(
        endpoints.map(({ url }) => api.get(url))
      );

      const failed = [];

      responses.forEach((result, index) => {
        const key = endpoints[index].key;

        if (result.status === "rejected") {
          failed.push(key);
          return;
        }

        const responseData = result.value.data;

        if (key === "profile") {
          setProfile(responseData);
        } else if (key === "attendance") {
          setAttendance(getRows(responseData));
        } else if (key === "payments") {
          setPayments(getRows(responseData));
        } else if (key === "results") {
          setResults(getRows(responseData));
        }
      });

      if (failed.length > 0) {
        setError(
          `Could not load: ${failed.join(", ")}. Please refresh or contact the school administrator.`
        );
      } else {
        setError("");
      }
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  let cancelled = false;

  async function initializeStudentData() {
    await Promise.resolve();

    if (!cancelled) {
      await loadStudentData();
    }
  }

  initializeStudentData();

  return () => {
    cancelled = true;
  };
}, [loadStudentData]);

  const totalPresent = attendance.filter(
    (item) => item.status === "Present"
  ).length;

  const totalAbsent = attendance.filter(
    (item) => item.status === "Absent"
  ).length;

  const totalPaid = payments.reduce(
    (total, item) => total + Number(item.amount_paid || 0),
    0
  );

  function formatDate(value) {
    if (!value) return "—";

    return new Date(`${value}T00:00:00`).toLocaleDateString("en-IN");
  }

  const pageTitles = {
    dashboard: "Student Dashboard",
    "student-profile": "My Profile",
    "student-attendance": "My Attendance",
    "student-payments": "Fee Payments",
    "student-results": "Examination Results",
  };

  if (loading) {
    return (
      <div className="page-content">
        <div className="loading-state">
          <LoaderCircle className="spin" />
          Loading your student information...
        </div>
      </div>
    );
  }

  return (
    <div className="page-content student-dashboard">
      <div className="page-heading">
        <div>
          <h1>{pageTitles[activePage] || "Student Portal"}</h1>
          <p>Welcome to your VMHS Student Portal.</p>
        </div>

        <button
          className="secondary-button"
          onClick={() => {
            setLoading(true);
            setError("");
            loadStudentData();
          }}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && (
        <div className="error-message">
          <AlertCircle size={17} />
          {error}
        </div>
      )}

      {profile ? (
        <>
          {/* STUDENT DASHBOARD STATISTICS */}
          {activePage === "dashboard" && (
            <div className="stats-grid student-stats-grid">
              <StatCard
                title="Total Attendance"
                value={attendance.length}
                icon={CalendarCheck}
                note="Recorded attendance days"
              />

              <StatCard
                title="Days Present"
                value={totalPresent}
                icon={GraduationCap}
                note="Present attendance records"
              />

              <StatCard
                title="Days Absent"
                value={totalAbsent}
                icon={AlertCircle}
                note="Absent attendance records"
              />

              <StatCard
                title="Total Fees Paid"
                value={`₹${totalPaid.toLocaleString("en-IN")}`}
                icon={Wallet}
                note="Recorded payments"
              />
            </div>
          )}

          {/* STUDENT PROFILE */}
          {(activePage === "dashboard" ||
            activePage === "student-profile") && (
            <section className="content-card student-profile-card">
              <div className="student-profile-heading">
                <div className="student-avatar">
                  <GraduationCap size={28} />
                </div>

                <div>
                  <h2>
                    {profile.first_name} {profile.last_name || ""}
                  </h2>
                  <p>Admission No: {profile.admission_number}</p>
                </div>
              </div>

              <div className="student-info-grid">
                <div>
                  <span>Class</span>
                  <strong>{profile.school_class_name || "—"}</strong>
                </div>

                <div>
                  <span>Section</span>
                  <strong>{profile.section_name || "—"}</strong>
                </div>

                <div>
                  <span>Academic Year</span>
                  <strong>{profile.academic_year_name || "—"}</strong>
                </div>

                <div>
                  <span>Parent / Guardian</span>
                  <strong>{profile.parent_name || "—"}</strong>
                </div>

                <div>
                  <span>Phone</span>
                  <strong>{profile.phone || "—"}</strong>
                </div>

                <div>
                  <span>Email</span>
                  <strong>{profile.email || "—"}</strong>
                </div>
              </div>
            </section>
          )}

          {/* STUDENT ATTENDANCE */}
          {(activePage === "dashboard" ||
            activePage === "student-attendance") && (
            <section className="content-card student-data-card">
              <div className="card-heading">
                <h2>My Attendance</h2>
                <span>{attendance.length} records</span>
              </div>

              {attendance.length === 0 ? (
                <div className="empty-state">
                  No attendance records available.
                </div>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Status</th>
                        <th>Remarks</th>
                      </tr>
                    </thead>

                    <tbody>
                      {attendance.map((item) => (
                        <tr key={item.id}>
                          <td>{formatDate(item.date)}</td>
                          <td>
                            <span
                              className={`status-pill ${
                                item.status === "Present"
                                  ? "active"
                                  : "inactive"
                              }`}
                            >
                              {item.status}
                            </span>
                          </td>
                          <td>{item.remarks || "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          )}

          {/* STUDENT FEE PAYMENTS */}
          {(activePage === "dashboard" ||
            activePage === "student-payments") && (
            <section className="content-card student-data-card">
              <div className="card-heading">
                <h2>My Fee Payments</h2>
                <span>{payments.length} records</span>
              </div>

              {payments.length === 0 ? (
                <div className="empty-state">
                  No payment records available.
                </div>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Receipt Number</th>
                        <th>Fee Type</th>
                        <th>Amount Paid</th>
                        <th>Payment Date</th>
                        <th>Method</th>
                      </tr>
                    </thead>

                    <tbody>
                      {payments.map((item) => (
                        <tr key={item.id}>
                          <td>{item.receipt_number}</td>
                          <td>{item.fee_type || "—"}</td>
                          <td>
                            ₹
                            {Number(item.amount_paid || 0).toLocaleString(
                              "en-IN"
                            )}
                          </td>
                          <td>{formatDate(item.payment_date)}</td>
                          <td>{item.payment_method || "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          )}

          {/* STUDENT EXAMINATION RESULTS */}
          {(activePage === "dashboard" ||
            activePage === "student-results") && (
            <section className="content-card student-data-card">
              <div className="card-heading">
                <h2>My Examination Results</h2>
                <span>{results.length} records</span>
              </div>

              {results.length === 0 ? (
                <div className="empty-state">
                  No examination results available.
                </div>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Examination</th>
                        <th>Subject</th>
                        <th>Marks</th>
                        <th>Maximum Marks</th>
                        <th>Grade</th>
                        <th>Remarks</th>
                      </tr>
                    </thead>

                    <tbody>
                      {results.map((item) => (
                        <tr key={item.id}>
                          <td>{item.exam_name}</td>
                          <td>{item.subject_name || "—"}</td>
                          <td>{item.marks_obtained}</td>
                          <td>{item.max_marks}</td>
                          <td>{item.grade || "—"}</td>
                          <td>{item.remarks || "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          )}
        </>
      ) : (
        <div className="error-message">
          <AlertCircle size={17} />
          Student profile could not be loaded. Please contact the school administrator.
        </div>
      )}
    </div>
  );
}


function RecordForm({ module, record, lookup, onSave, onClose, saving }) {
  const [form, setForm] = useState(() => {
  const initial = {};

  module.fields.forEach((field) => {
    if (field.type === "password") {
      initial[field.name] = "";
    } else if (field.type === "boolean") {
      initial[field.name] = record
        ? Boolean(record[field.name])
        : false;
    } else if (field.type === "multi-relation") {
      initial[field.name] = record?.[field.name] || [];
    } else {
      initial[field.name] = record?.[field.name] ?? "";
    }
  });

  return initial;
});

  const [formError, setFormError] = useState("");

  function update(name, value) {
    setForm((current) => ({ ...current, [name]: value }));
  }

  function submit(event) {
    event.preventDefault();
    setFormError("");

    const payload = {};

    for (const field of module.fields) {
      let value = form[field.name];
        if (field.type === "password" && !value) {
          continue;
        }

      if (field.type === "boolean") {
        payload[field.name] = Boolean(value);
      } else if (field.type === "multi-relation") {
        payload[field.name] = (value || []).map(Number);
      } else if (field.type === "relation") {
        payload[field.name] = value === "" ? null : Number(value);
      } else if (field.type === "number") {
        payload[field.name] = value === "" ? null : Number(value);
      } else {
  payload[field.name] =
    field.type === "date" && value === ""
      ? null
      : value;
}

      if (
  field.required &&
  (value === "" || value === null || value === undefined)
) {
        setFormError(`${field.label} is required.`);
        return;
      }
    }

    if (module.key === "results") {
      const exam = lookup.exams.find((item) => String(item.id) === String(form.exam));
      if (exam && Number(form.marks_obtained) > Number(exam.max_marks)) {
        setFormError(`Marks cannot exceed ${exam.max_marks}.`);
        return;
      }
    }

    onSave(payload);
  }

  function renderField(field) {
    const value = form[field.name];

    if (field.type === "boolean") {
      return (
        <label className="checkbox-field" key={field.name}>
          <input
            type="checkbox"
            checked={Boolean(value)}
            onChange={(e) => update(field.name, e.target.checked)}
          />
          <span>{field.label}</span>
        </label>
      );
    }

    if (field.type === "select") {
      return (
        <div className="form-field" key={field.name}>
          <label>{field.label}{field.required ? " *" : ""}</label>
          <select
            value={value}
            required={field.required}
            onChange={(e) => update(field.name, e.target.value)}
          >
            <option value="">Select {field.label}</option>
            {field.options.map((option) => <option key={option} value={option}>{option}</option>)}
          </select>
        </div>
      );
    }

    if (field.type === "relation") {
      const options = lookup[field.source] || [];
      return (
        <div className="form-field" key={field.name}>
          <label>{field.label}{field.required ? " *" : ""}</label>
          <select
            value={value}
            required={field.required}
            onChange={(e) => update(field.name, e.target.value)}
          >
            <option value="">{field.nullable ? "None" : `Select ${field.label}`}</option>
            {options.map((item) => (
              <option key={item.id} value={item.id}>{getRecordLabel(item, field.source)}</option>
            ))}
          </select>
          {options.length === 0 && <small className="field-help">Add records in the relevant module first.</small>}
        </div>
      );
    }

    if (field.type === "multi-relation") {
      const options = lookup[field.source] || [];
      return (
        <div className="form-field" key={field.name}>
          <label>{field.label}</label>
          <select
            multiple
            value={value}
            onChange={(e) => update(field.name, Array.from(e.target.selectedOptions, (o) => o.value))}
          >
            {options.map((item) => (
              <option key={item.id} value={item.id}>{getRecordLabel(item, field.source)}</option>
            ))}
          </select>
          <small className="field-help">Hold Ctrl (Windows) to select multiple teachers.</small>
        </div>
      );
    }

    if (field.type === "textarea") {
      return (
        <div className="form-field full-span" key={field.name}>
          <label>{field.label}{field.required ? " *" : ""}</label>
          <textarea
            value={value}
            required={field.required}
            rows={3}
            onChange={(e) => update(field.name, e.target.value)}
          />
        </div>
      );
    }

    return (
      <div className="form-field" key={field.name}>
        <label>{field.label}{field.required ? " *" : ""}</label>
        <input
          type={field.type || "text"}
          value={value}
          required={field.required}
          step={field.type === "number" ? "0.01" : undefined}
          min={field.type === "number" ? "0" : undefined}
          onChange={(e) => update(field.name, e.target.value)}
        />
      </div>
    );
  }

  return (
    <div className="modal-backdrop" onMouseDown={(e) => {
      if (e.target === e.currentTarget) onClose();
    }}>
      <form className="record-modal" onSubmit={submit}>
        <div className="modal-heading">
          <div>
            <h2>{record ? `Edit ${module.title.slice(0, -1)}` : `Add ${module.title.slice(0, -1)}`}</h2>
            <p>Enter the record details below.</p>
          </div>
          <button type="button" className="icon-button" onClick={onClose}><X size={20} /></button>
        </div>

        {formError && <div className="error-message"><AlertCircle size={17} />{formError}</div>}

        <div className="form-grid">
          {module.fields.map(renderField)}
        </div>

        <div className="modal-actions">
          <button type="button" className="secondary-button" onClick={onClose}>Cancel</button>
          <button className="primary-button" disabled={saving}>
            {saving ? <LoaderCircle className="spin" size={17} /> : <CheckCircle size={17} />}
            {saving ? "Saving..." : "Save Record"}
          </button>
        </div>
      </form>
    </div>
  );
}

function ModulePage({
  module,
  lookup,
  onDataChanged,
  canAdd,
  canEdit,
  canDelete,
}) {

  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [search, setSearch] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);

  const loadRecords = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get(module.endpoint);
      setRecords(getRows(response.data));
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [module.endpoint]);

  useEffect(() => {
    const timer = setTimeout(loadRecords, 0);
    return () => clearTimeout(timer);
  }, [loadRecords]);

  const filteredRecords = useMemo(() => {
    const term = search.toLowerCase().trim();
    if (!term) return records;

    return records.filter((record) =>
      Object.values(record).some((value) =>
        displayValue(value).toLowerCase().includes(term)
      )
    );
  }, [records, search]);

  function openAdd() {
    setEditing(null);
    setModalOpen(true);
    setError("");
  }

  function openEdit(record) {
    setEditing(record);
    setModalOpen(true);
    setError("");
  }

  async function saveRecord(payload) {
    setSaving(true);
    setError("");
    setNotice("");

    try {
      if (editing) {
        await api.put(`${module.endpoint}${editing.id}/`, payload);
        setNotice("Record updated successfully.");
      } else {
        await api.post(module.endpoint, payload);
        setNotice("Record added successfully.");
      }

      setModalOpen(false);
      setEditing(null);
      await loadRecords();
      onDataChanged();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function deleteRecord(record) {
    const label = record.admission_number || record.name ||
      record.title || record.employee_id || `record #${record.id}`;

    if (!window.confirm(`Are you sure you want to delete ${label}?`)) return;

    setError("");
    setNotice("");

    try {
      await api.delete(`${module.endpoint}${record.id}/`);
      setNotice("Record deleted successfully.");
      await loadRecords();
      onDataChanged();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <h1>{module.title}</h1>
          <p>Manage {module.title.toLowerCase()} records.</p>
        </div>
        {canAdd && (
          <button className="primary-button" onClick={openAdd}>
            <Plus size={17} /> Add {module.title.slice(0, -1)}
          </button>
        )}
      </div>

      <div className="content-card">
        <div className="table-toolbar">
          <div className="search-box">
            <Search size={17} />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={`Search ${module.title.toLowerCase()}...`}
            />
          </div>
          <div className="toolbar-right">
            <span className="record-count">{filteredRecords.length} records</span>
            <button className="secondary-button" onClick={loadRecords}>
              <RefreshCw size={16} /> Refresh
            </button>
          </div>
        </div>

        {error && <div className="error-message"><AlertCircle size={17} />{error}</div>}
        {notice && <div className="success-message"><CheckCircle size={17} />{notice}</div>}

        {loading ? (
          <div className="loading-state"><LoaderCircle className="spin" /> Loading records...</div>
        ) : filteredRecords.length === 0 ? (
          <div className="empty-state">
            <FileText size={30} />
            <strong>No records found</strong>
            <span>{search ? "Try another search term." : `Add your first ${module.title.toLowerCase().slice(0, -1)} record.`}</span>
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  {module.columns.map((column) => (
                    <th key={column}>{column.replaceAll("_", " ")}</th>
                  ))}
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredRecords.map((record) => (
                  <tr key={record.id}>
                    {module.columns.map((column) => (
                      <td key={column}>
                        {column === "is_active" || column === "is_current" ? (
                          <span className={`status-pill ${record[column] ? "active" : "inactive"}`}>
                            {record[column] ? "Yes" : "No"}
                          </span>
                        ) : displayValue(record[column])}
                      </td>
                    ))}
                    <td>
                      <div className="row-actions">
                        {canEdit && (
  <button
    className="icon-button edit-button"
    title="Edit"
    onClick={() => openEdit(record)}
  >
    <Pencil size={16} />
  </button>
)}
                        {canDelete && (
                          <button className="icon-button delete-button" title="Delete" onClick={() => deleteRecord(record)}>
                            <Trash2 size={16} />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <RecordForm
          module={module}
          record={editing}
          lookup={lookup}
          saving={saving}
          onSave={saveRecord}
          onClose={() => {
            if (!saving) {
              setModalOpen(false);
              setEditing(null);
            }
          }}
        />
      )}
    </div>
  );
}

function AttendancePage({ lookup, currentUser, role }) {
  const today = new Date();
  const localDate = [
    today.getFullYear(),
    String(today.getMonth() + 1).padStart(2, "0"),
    String(today.getDate()).padStart(2, "0"),
  ].join("-");

  const [classId, setClassId] = useState("");
  const [sectionId, setSectionId] = useState("");
  const [date, setDate] = useState(localDate);
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  // Read the teacher's assigned classes and sections.
  const assignments = currentUser?.assignments || [];
  console.log("Teacher user:", currentUser);
console.log("Teacher assignments:", assignments);
console.log("Selected values:", { classId, sectionId, date });

  function getId(value) {
  if (value && typeof value === "object") {
    return String(value.id ?? value.pk ?? "");
  }
  return String(value ?? "");
}

  const teacherClasses = assignments
  .map((item) => {
    const id = getId(
      item.school_class_id ??
      item.school_class ??
      item.class_id ??
      item.school_class?.id
    );

    const classRecord = (lookup.classes || []).find(
      (c) => String(c.id) === id
    );

    return {
      id,
      name:
        item.class_name ||
        item.school_class_name ||
        classRecord?.name ||
        `Class ${id}`,
    };
  })
  .filter((item) => item.id && item.id !== "undefined")
  .filter((item, index, array) =>
    array.findIndex((other) => other.id === item.id) === index
  );

  const availableClasses = role === "Teacher"
    ? teacherClasses
    : (lookup.classes || []).map((item) => ({
        id: String(item.id),
        name: item.name,
      }));

  const availableSections = role === "Teacher"
    ? assignments
        .filter((item) =>
          getId(item.school_class_id ?? item.school_class ?? item.class_id) === classId
        )
        .map((item) => ({
          id: getId(item.section_id ?? item.section),
          name: item.section_name ||
            lookup.sections?.find(
              (s) => String(s.id) === getId(item.section_id ?? item.section)
            )?.name,
        }))
        .filter((item) => item.id)
        .filter((item, index, array) =>
          array.findIndex((other) => other.id === item.id) === index
        )
    : (lookup.sections || [])
        .filter((item) =>
          String(item.school_class_id ?? item.school_class) === classId
        )
        .map((item) => ({
          id: String(item.id),
          name: item.name,
        }));
  console.log("Teacher user:", currentUser);
console.log("Teacher assignments:", assignments);
console.log("Available classes:", availableClasses);
console.log("Available sections:", availableSections);
console.log("Selected values:", { classId, sectionId, date });

  async function loadRegister() {
    if (!classId || !sectionId || !date) {
      setStudents([]);
      return;
    }

    setLoading(true);
    setError("");
    setNotice("");

    try {
      const response = await api.get("attendance/class-register/", {
        params: {
          class_id: classId,
          section_id: sectionId,
          date: date,
        },
      });

      const rows = response.data.students || [];

      setStudents(
        rows.map((student) => ({
          ...student,
          status: student.status || "Present",
          remarks: student.remarks || "",
        }))
      );
    } catch (err) {
      setStudents([]);
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
  if (!classId || !sectionId || !date) return;

  let cancelled = false;

  const fetchRegister = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("attendance/class-register/", {
        params: {
          class_id: classId,
          section_id: sectionId,
          date,
        },
      });

      if (!cancelled) {
        setStudents(
          (response.data.students || []).map((student) => ({
            ...student,
            status: student.status || "Present",
            remarks: student.remarks || "",
          }))
        );
      }
    } catch (err) {
      if (!cancelled) {
        setStudents([]);
        setError(getErrorMessage(err));
      }
    } finally {
      if (!cancelled) {
        setLoading(false);
      }
    }
  };

  fetchRegister();

  return () => {
    cancelled = true;
  };
}, [classId, sectionId, date]);

  function updateStudent(studentId, field, value) {
    setStudents((current) =>
      current.map((student) =>
        String(student.student_id) === String(studentId)
          ? { ...student, [field]: value }
          : student
      )
    );
  }
  function markAllStudents(status) {
  setStudents((current) =>
    current.map((student) => ({
      ...student,
      status: status,
    }))
  );

  setError("");
  setNotice("");
}

  async function saveAttendance() {
    if (!classId || !sectionId || !date) {
      setError("Please select a class, section and date.");
      return;
    }

    if (students.length === 0) {
      setError("There are no students to save.");
      return;
    }

    setSaving(true);
    setError("");
    setNotice("");

    try {
      const payload = {
        class_id: Number(classId),
        section_id: Number(sectionId),
        date: date,
        records: students.map((student) => ({
          student_id: student.student_id,
          status: student.status,
          remarks: student.remarks || "",
        })),
      };

      await api.post("attendance/save-class-register/", payload);

      setNotice("Attendance saved successfully.");
      await loadRegister();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <h1>Attendance</h1>
          <p>Select a class and section to mark student attendance.</p>
        </div>
      </div>

      <div className="content-card">
        <div className="form-grid">
          <div className="form-field">
            <label>Class</label>
            <select
              value={classId}
              onChange={(e) => {
                setClassId(e.target.value);
                setSectionId("");
                setStudents([]);
              }}
            >
              <option value="">Select Class</option>
              {availableClasses.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name || `Class ${item.id}`}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label>Section</label>
            <select
              value={sectionId}
              disabled={!classId}
              onChange={(e) => setSectionId(e.target.value)}
            >
              <option value="">Select Section</option>
              {availableSections.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name || `Section ${item.id}`}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label>Date</label>
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
            />
          </div>
        </div>
      </div>

      {error && (
        <div className="error-message">
          <AlertCircle size={17} /> {error}
        </div>
      )}

      {notice && (
        <div className="success-message">
          <CheckCircle size={17} /> {notice}
        </div>
      )}

      <div className="content-card">
        <div className="card-heading">
          <h2>Student Attendance Register</h2>
          <span>{students.length} students</span>
        </div>

        {loading ? (
          <div className="loading-state">
            <LoaderCircle className="spin" /> Loading students...
          </div>
        ) : !classId || !sectionId ? (
          <div className="empty-state">
            Please select a class and section.
          </div>
        ) : students.length === 0 ? (
          <div className="empty-state">
            No students found for this class and section.
          </div>
        ) : (
          <>
            <div className="table-wrap">
              <table>
              <div className="attendance-bulk-actions">
  <button
    type="button"
    className="primary-button"
    onClick={() => markAllStudents("Present")}
    disabled={saving}
  >
    <CheckCircle size={17} />
    Mark All Present
  </button>

  <button
    type="button"
    className="secondary-button"
    onClick={() => markAllStudents("Absent")}
    disabled={saving}
  >
    <X size={17} />
    Mark All Absent
  </button>
</div>
                <thead>
                  <tr>
                    <th>Student</th>
                    <th>Attendance Status</th>
                    <th>Remarks</th>
                  </tr>
                </thead>
                <tbody>
                  {students.map((student) => (
                    <tr key={student.student_id}>
                      <td>{student.student_name}</td>
                      <td>
                        <select
  value={student.status}
  onChange={(e) =>
    updateStudent(
      student.student_id,
      "status",
      e.target.value
    )
  }
>
  <option value="Present">Present</option>
  <option value="Absent">Absent</option>
</select>
                      </td>
                      <td>
                        <input
                          value={student.remarks}
                          placeholder="Optional remarks"
                          onChange={(e) =>
                            updateStudent(
                              student.student_id,
                              "remarks",
                              e.target.value
                            )
                          }
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="modal-actions">
              <button
                className="secondary-button"
                onClick={loadRegister}
                disabled={saving}
              >
                <RefreshCw size={16} /> Reload
              </button>

              <button
                className="primary-button"
                onClick={saveAttendance}
                disabled={saving}
              >
                {saving ? (
                  <LoaderCircle className="spin" size={17} />
                ) : (
                  <CheckCircle size={17} />
                )}
                {saving ? "Saving..." : "Save Attendance"}
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function GroupedModulePage({ pageKey, lookup, onDataChanged, role }) {
  const moduleKeys = PAGE_MODULES[pageKey] || [];

  const [selectedModule, setSelectedModule] = useState(
    moduleKeys[0] || ""
  );

  const activeModule = modules.find(
    (item) => item.key === selectedModule
  );

  return (
    <div>
      <div className="module-tabs">
        {moduleKeys.map((key) => {
          const item = modules.find((module) => module.key === key);

          return (
            <button
              key={key}
              className={`module-tab ${
                selectedModule === key ? "active" : ""
              }`}
              onClick={() => setSelectedModule(key)}
            >
              {item?.title}
            </button>
          );
        })}
      </div>

      {activeModule && (
        <ModulePage
          key={activeModule.key}
          module={activeModule}
          lookup={lookup}
          onDataChanged={onDataChanged}
          canAdd={canDo(role, activeModule.key, "add")}
          canEdit={canDo(role, activeModule.key, "change")}
          canDelete={canDo(role, activeModule.key, "delete")}
        />
      )}
    </div>
  );
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(
    Boolean(localStorage.getItem("vmhs_token"))
  );
  const [activePage, setActivePage] = useState("dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [lookup, setLookup] = useState({});
  const [, setLookupError] = useState("");
  const [currentUser, setCurrentUser] = useState(null);
  const [, setUserError] = useState("");

    useEffect(() => {
    if (!authenticated) return;

    let active = true;

    async function loadCurrentUser() {
      try {
        const user = await getCurrentUser();

        if (active) {
          setCurrentUser(user);
          setUserError("");
        }
      } catch (error) {
        if (active) {
          setUserError(getErrorMessage(error));
        }
      }
    }

    loadCurrentUser();

    return () => {
      active = false;
    };
  }, [authenticated]);


  const loadLookup = useCallback(async () => {
    const sources = [
      "students", "teachers", "parents", "classes", "sections",
      "academic-years", "subjects", "fee-structures", "exams",
    ];

    try {
      const responses = await Promise.all(
        sources.map((source) => api.get(`${source}/`))
      );

      const result = {};
      sources.forEach((source, index) => {
        result[source] = getRows(responses[index].data);
      });

      setLookup(result);
      setLookupError("");
    } catch (err) {
      setLookupError(getErrorMessage(err));
    }
  }, []);

    useEffect(() => {
    function handleSessionExpired() {
      setAuthenticated(false);
      setCurrentUser(null);
      setActivePage("dashboard");
      setLookup({});
    }

    window.addEventListener("vmhs-session-expired", handleSessionExpired);

    return () => {
      window.removeEventListener("vmhs-session-expired", handleSessionExpired);
    };
  }, []);

  useEffect(() => {
  if (!authenticated || !currentUser) return;

  // Students should not load staff lookup data
  if (currentUser.is_student) return;

  const timer = setTimeout(loadLookup, 0);

  return () => clearTimeout(timer);
}, [authenticated, currentUser, loadLookup]);

  function handleLogout() {
  logoutUser();
  setAuthenticated(false);
  setCurrentUser(null);
  setActivePage("dashboard");
  setLookup({});
}


if (!authenticated) {
  return <LoginScreen onLogin={() => setAuthenticated(true)} />;
}




const activeModule = modules.find(
  (item) => item.key === activePage
);

const userRole = currentUser?.roles?.includes("Admin")
  ? "Admin"
  : currentUser?.role;

const allowedPages = ROLE_ACCESS[userRole] || ["dashboard"];

const visibleNavItems = navItems.filter((item) =>
  allowedPages.includes(item.key)
);

const studentNavItems = [
  { key: "dashboard", title: "Dashboard", icon: LayoutDashboard },
  { key: "student-profile", title: "My Profile", icon: UserRound },
  { key: "student-attendance", title: "My Attendance", icon: CalendarCheck },
  { key: "student-payments", title: "Fee Payments", icon: Wallet },
  { key: "student-results", title: "Examination Results", icon: ClipboardList },
];

return (


  <div className="app">
      {sidebarOpen && (
        <button
          className="sidebar-overlay"
          aria-label="Close menu"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      
<aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
  <div className="brand">
    <div className="brand-icon"><School size={25} /></div>
    <div>
      <strong>VMHS</strong>
      <span>{currentUser?.is_student ? "Student Portal" : "School ERP"}</span>
    </div>
    <button
      className="mobile-close icon-button"
      onClick={() => setSidebarOpen(false)}
    >
      <X size={19} />
    </button>
  </div>

  <div className="nav-label">
    {currentUser?.is_student ? "STUDENT MENU" : "MAIN MENU"}
  </div>

  <nav className="sidebar-nav">
    {(currentUser?.is_student ? studentNavItems : visibleNavItems).map((item) => {
      const Icon = item.icon;

      return (
        <button
          key={item.key}
          className={`nav-item ${activePage === item.key ? "nav-active" : ""}`}
          onClick={() => {
            setActivePage(item.key);
            setSidebarOpen(false);
          }}
        >
          <Icon size={19} />
          <span>{item.title}</span>
          {activePage === item.key && (
            <ChevronDown className="nav-indicator" size={15} />
          )}
        </button>
      );
    })}
  </nav>

  <div className="sidebar-bottom">
    {!currentUser?.is_student && (
      <button
        className="nav-item"
        onClick={() => {
          setActivePage("settings");
          setSidebarOpen(false);
        }}
      >
        <Settings size={19} />
        <span>Settings</span>
      </button>
    )}

    <button className="nav-item logout-item" onClick={handleLogout}>
      <LogOut size={19} />
      <span>Logout</span>
    </button>
  </div>
</aside>


      
<main className="main-area">
  <header className="topbar">
    <div className="topbar-left">
      <button
        className="icon-button menu-toggle"
        onClick={() => setSidebarOpen(true)}
      >
        <Menu size={22} />
      </button>

      <div className="breadcrumb">
        VMHS <span>/</span>{" "}
        {activePage === "dashboard"
          ? "Dashboard"
          : activePage === "settings"
            ? "Settings"
            : activeModule?.title || activePage}
      </div>
    </div>

    <div className="topbar-right">
      <span className="admin-label">
        <UserRound size={17} />
        {currentUser
          ? `${currentUser.username} (${userRole || "No Role"})`
          : "Loading user..."}
      </span>

      <button
        className="icon-button"
        title="Logout"
        onClick={handleLogout}
      >
        <LogOut size={19} />
      </button>
    </div>
  </header>

  
{/* Main page content */}
{currentUser?.is_student ? (
  <StudentDashboard activePage={activePage} />
) : activePage === "dashboard" ? (
  <Dashboard
    onNavigate={setActivePage}
    role={userRole}
  />
) : activePage === "settings" ? (
    <div className="page-content">
      <div className="page-heading">
        <div>
          <h1>Settings</h1>
          <p>VMHS School ERP application settings.</p>
        </div>
      </div>

      <div className="content-card settings-card">
        <Settings size={28} />
        <h2>Application Settings</h2>
        <p>
          System configuration and user settings can be added here
          in a future phase.
        </p>
        <button
          className="secondary-button"
          onClick={handleLogout}
        >
          <LogOut size={16} /> Logout
        </button>
      </div>
    </div>

    ) : activePage === "attendance" ? (
  <AttendancePage
    lookup={lookup}
    currentUser={currentUser}
    role={userRole}
  />
) : PAGE_MODULES[activePage]?.length ? (
    <GroupedModulePage
      key={activePage}
      pageKey={activePage}
      lookup={lookup}
      onDataChanged={loadLookup}
      role={userRole}
    />
    
    ) : activeModule ? (
    <ModulePage
      module={activeModule}
      lookup={lookup}
      onDataChanged={loadLookup}
      canAdd={canDo(userRole, activeModule.key, "add")}
      canEdit={canDo(userRole, activeModule.key, "change")}
      canDelete={canDo(userRole, activeModule.key, "delete")}
    />
  ) : null}
</main>
</div>
);
}
