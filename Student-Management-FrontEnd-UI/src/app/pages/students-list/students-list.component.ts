import { Component, OnInit } from '@angular/core';
import { StudentsService } from '../../services/students.service';
import { Student } from '../../models/student';
import { Router } from '@angular/router';
import { Subject } from '../../models/subject';
import { AuthService } from '../../core/auth/auth.service';

@Component({
  selector: 'app-students-list',
  templateUrl: './students-list.component.html'
})
export class StudentsListComponent implements OnInit {
  students: Student[] = [];
  loading = true;
  
  // Removed: Add Student functionality - students should only be created through backend/admin panel

  constructor(
    private api: StudentsService, 
    private router: Router,
    private auth: AuthService
  ) {}

  ngOnInit() {
    // Redirect teachers to their dashboard (check after profile loads)
    if (this.auth.isTeacher) {
      this.router.navigate(['/teacher']);
      return;
    }
    this.loadStudents();
  }

  loadStudents() {
    this.loading = true;
    this.api.list().subscribe({
      next: (s) => { 
        // Ensure subjects array exists for each student (fallback to empty array)
        this.students = s.map(student => ({
          ...student,
          subjects: student.subjects || []
        }));
        this.loading = false; 
      },
      error: (err) => {
        console.error('Error loading students:', err);
        console.error('Error details:', {
          status: err.status,
          statusText: err.statusText,
          error: err.error,
          message: err.message
        });
        this.loading = false;
        
        if (err.status === 500) {
          alert('Server error (500). The backend may need to be updated to support the new subjects structure. Check backend logs for details.');
        } else {
          alert(`Error loading students: ${err.status} ${err.statusText}`);
        }
      }
    });
  }

  view(s: Student) { 
    this.router.navigate(['/students', s.id]); 
  }

  getWorstAttendance(subjects?: Subject[]): number {
    if (!subjects || subjects.length === 0) return 0;
    const percentages = subjects
      .filter(s => s && s.classes_held > 0)
      .map(s => (s.classes_attended / s.classes_held) * 100);
    return percentages.length > 0 ? Math.min(...percentages) : 0;
  }

  // Removed: addStudent() and cancelAddStudent() methods - students should only be created through backend/admin panel
}
