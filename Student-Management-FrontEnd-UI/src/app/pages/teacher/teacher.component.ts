import { Component, OnInit } from '@angular/core';
import { StudentsService } from '../../services/students.service';
import { Student } from '../../models/student';
import { AuthService } from '../../core/auth/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-teacher',
  templateUrl: './teacher.component.html'
})
export class TeacherComponent implements OnInit {
  students: Student[] = [];
  loading = true;
  teacherSubjects: string[] = [];

  constructor(
    private api: StudentsService, 
    private auth: AuthService,
    private router: Router
  ) {}

  ngOnInit() {
    // Redirect if not teacher
    if (!this.auth.isTeacher) {
      this.router.navigate(['/students']);
      return;
    }

    // Get teacher subjects
    this.teacherSubjects = this.auth.currentUser?.teacher_subjects || [];
    
    // Load students (backend should filter to only students with teacher's subjects)
    this.loadStudents();
  }

  loadStudents() {
    this.loading = true;
    this.api.list().subscribe({
      next: (s) => {
        // Filter students to only those with teacher's subjects (if backend doesn't filter)
        this.students = s.filter(student => {
          if (!student.subjects || student.subjects.length === 0) return false;
          
          // Check if student has any subjects taught by this teacher
          return student.subjects.some(subject => 
            this.teacherSubjects.some(ts => 
              subject.name.toLowerCase().includes(ts.toLowerCase()) ||
              subject.code?.toLowerCase().includes(ts.toLowerCase())
            )
          );
        });
        this.loading = false;
      },
      error: (err) => {
        console.error('Error loading students:', err);
        this.loading = false;
        alert('Error loading students. Please try again.');
      }
    });
  }

  getSubjectMarks(student: Student, subjectName: string): number | null {
    const subject = student.subjects?.find(s => 
      s.name.toLowerCase().includes(subjectName.toLowerCase()) ||
      s.code?.toLowerCase().includes(subjectName.toLowerCase())
    );
    return subject?.marks ?? null;
  }

  getSubjectMarksDisplay(student: Student, subjectName: string): string {
    const marks = this.getSubjectMarks(student, subjectName);
    return marks !== null && marks !== undefined ? marks.toString() : '—';
  }

  getSubjectAttendance(student: Student, subjectName: string): string {
    const subject = student.subjects?.find(s => 
      s.name.toLowerCase().includes(subjectName.toLowerCase()) ||
      s.code?.toLowerCase().includes(subjectName.toLowerCase())
    );
    if (!subject || subject.classes_held === 0) return '—';
    const percent = (subject.classes_attended / subject.classes_held) * 100;
    return `${percent.toFixed(0)}%`;
  }
}

