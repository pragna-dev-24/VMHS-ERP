
import { useState, useEffect } from "react";
import {
  LayoutDashboard,
  Users,
  ClipboardCheck,
  Wallet,
  GraduationCap,
  Plus,
  Search,
  Trash2,
  RefreshCw
} from "lucide-react";

import "./App.css";

function App() {
    const [backendStatus, setBackendStatus] = useState("Checking...");

useEffect(() => {
  fetch("http://127.0.0.1:8000/api/students/")
    .then(response => {
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      return response.json();
    })
    .then(data => {
      setBackendStatus("Connected");
      console.log("Backend response:", data);
    })
    .catch(error => {
      setBackendStatus("Connection failed");
      console.error("Backend error:", error);
    });
}, []);
  const [activePage, setActivePage] = useState("Dashboard");
  const [students, setStudents] = useState([
    { id: 1, name: "Rahul Kumar", className: "10th", phone: "9876543210" },
    { id: 2, name: "Priya Sharma", className: "9th", phone: "9876543211" },
    { id: 3, name: "Arjun Reddy", className: "8th", phone: "9876543212" }
  ]);

  const [search, setSearch] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [newStudent, setNewStudent] = useState({
    name: "",
    className: "",
    phone: ""
  });

  const menu = [
    { name: "Dashboard", icon: LayoutDashboard },
    { name: "Students", icon: Users },
    { name: "Attendance", icon: ClipboardCheck },
    { name: "Fees", icon: Wallet }
  ];

  function addStudent(e) {
    e.preventDefault();

    if (!newStudent.name || !newStudent.className) return;

    setStudents([
      ...students,
      { ...newStudent, id: Date.now() }
    ]);

    setNewStudent({ name: "", className: "", phone: "" });
    setShowForm(false);
  }

  function deleteStudent(id) {
    setStudents(students.filter(student => student.id !== id));
  }

  const filteredStudents = students.filter(student =>
    student.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="app">

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <GraduationCap size={25} />
          </div>
          <div>
            <strong>VMHS ERP</strong>
            <small>School Management</small>
          </div>
        </div>

        <p className="nav-label">MAIN MENU</p>

        {menu.map(item => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              className={`nav-item ${
                activePage === item.name ? "active" : ""
              }`}
              onClick={() => setActivePage(item.name)}
            >
              <Icon size={19} />
              {item.name}
            </button>
          );
        })}

        <div className="sidebar-bottom">
          VMHS ERP System<br />
          School Administration
        </div>
      </aside>

      <main className="main">

        <header className="topbar">
          <div>
            <strong>{activePage}</strong><br />
            <small>
  Welcome to VMHS ERP | Backend: {backendStatus}
</small>
          </div>

          <button
            className="refresh"
            onClick={() => window.location.reload()}
          >
            <RefreshCw size={16} /> Refresh
          </button>
        </header>

        <section className="content">

          {activePage === "Dashboard" && (
            <>
              <h1>Dashboard Overview</h1>
              <p className="subtitle">
                Welcome back! Here is your school summary.
              </p>

              <div className="stats">
                <div className="stat-card">
                  <div>
                    <span>Total Students</span>
                    <h2>{students.length}</h2>
                  </div>
                  <Users className="stat-icon" size={45} />
                </div>

                <div className="stat-card">
                  <div>
                    <span>Present Today</span>
                    <h2>0</h2>
                  </div>
                  <ClipboardCheck className="stat-icon" size={45} />
                </div>

                <div className="stat-card">
                  <div>
                    <span>Fees Collected</span>
                    <h2>₹0</h2>
                  </div>
                  <Wallet className="stat-icon" size={45} />
                </div>

                <div className="stat-card">
                  <div>
                    <span>Total Classes</span>
                    <h2>10</h2>
                  </div>
                  <GraduationCap className="stat-icon" size={45} />
                </div>
              </div>

              <div className="panel">
                <h2>Recent Students</h2>

                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Student Name</th>
                        <th>Class</th>
                        <th>Phone</th>
                      </tr>
                    </thead>

                    <tbody>
                      {students.slice(0, 5).map(student => (
                        <tr key={student.id}>
                          <td>{student.name}</td>
                          <td>{student.className}</td>
                          <td>{student.phone}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}

          {activePage === "Students" && (
            <>
              <h1>Student Management</h1>
              <p className="subtitle">
                Add, view and manage student records.
              </p>

              <div className="panel">
                <div className="panel-heading">
                  <h2>All Students ({students.length})</h2>

                  <button onClick={() => setShowForm(!showForm)}>
                    <Plus size={16} /> Add Student
                  </button>
                </div>

                {showForm && (
                  <form className="form-grid" onSubmit={addStudent}>
                    <label className="field">
                      Student Name
                      <input
                        required
                        value={newStudent.name}
                        onChange={e => setNewStudent({
                          ...newStudent,
                          name: e.target.value
                        })}
                        placeholder="Enter student name"
                      />
                    </label>

                    <label className="field">
                      Class
                      <input
                        required
                        value={newStudent.className}
                        onChange={e => setNewStudent({
                          ...newStudent,
                          className: e.target.value
                        })}
                        placeholder="Example: 10th"
                      />
                    </label>

                    <label className="field full">
                      Phone Number
                      <input
                        value={newStudent.phone}
                        onChange={e => setNewStudent({
                          ...newStudent,
                          phone: e.target.value
                        })}
                        placeholder="Enter phone number"
                      />
                    </label>

                    <div className="full">
                      <button className="primary" type="submit">
                        <Plus size={17} /> Save Student
                      </button>
                    </div>
                  </form>
                )}

                <div className="search">
                  <Search size={17} />
                  <input
                    placeholder="Search students..."
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                  />
                </div>

                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Class</th>
                        <th>Phone</th>
                        <th>Action</th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredStudents.map(student => (
                        <tr key={student.id}>
                          <td>{student.id}</td>
                          <td>{student.name}</td>
                          <td>{student.className}</td>
                          <td>{student.phone}</td>
                          <td>
                            <button
                              className="delete"
                              onClick={() => deleteStudent(student.id)}
                            >
                              <Trash2 size={16} />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}

          {activePage === "Attendance" && (
            <>
              <h1>Attendance Management</h1>
              <p className="subtitle">
                Attendance overview for students.
              </p>
              <div className="panel">
                <h2>Today's Attendance</h2>
                <p>Total Students: {students.length}</p>
                <p>Attendance records have not been entered yet.</p>
              </div>
            </>
          )}

          {activePage === "Fees" && (
            <>
              <h1>Fee Management</h1>
              <p className="subtitle">
                Manage student fee information.
              </p>
              <div className="panel">
                <h2>Fee Summary</h2>
                <div className="fee-summary">
                  <p>Total Students: {students.length}</p>
                  <p>Fees Collected: ₹0</p>
                  <p>Pending Fees: ₹0</p>
                </div>
              </div>
            </>
          )}

        </section>
      </main>
    </div>
  );
}

export default App;
