import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { StudentsService } from '../../services/students.service';
import { Student } from '../../models/student';
import { Payment } from '../../models/payment';
import { Subject } from '../../models/subject';
import { AuthService } from '../../core/auth/auth.service';

@Component({
  selector: 'app-student-detail',
  templateUrl: './student-detail.component.html'
})
export class StudentDetailComponent implements OnInit {
  student?: Student;
  future = 10;
  readonly target = 0.75; // Fixed threshold: 75%
  advice?: number;
  risk?: { 
    risk: number; 
    reasons: string[]; 
    method?: string;
    ai_confidence?: number;
  };
  
  // Per-subject data (legacy - keeping for backward compatibility during transition)
  classesHeld: number = 0;
  classesAttended: number = 0;
  
  // Subject-specific data
  editingSubjects: { [key: number]: { classesHeld: number; classesAttended: number; marks?: number } } = {};
  expandedSubjects: { [key: number]: boolean } = {}; // Track which subjects are expanded
  subjectStats: { [key: string]: { average?: number; stdDev?: number } } = {}; // Subject stats cache

  // Edit student name
  editingName = false;
  editedName = '';
  savingName = false;

  // Add payment
  showAddPayment = false;
  newPayment: Partial<Payment> = {
    amount: 0,
    due_date: new Date().toISOString().split('T')[0], // Today's date
    paid: false,
    note: ''
  };
  savingPayment = false;

  constructor(
    private route: ActivatedRoute, 
    private api: StudentsService,
    private auth: AuthService,
    private router: Router
  ) {}

  get isTeacher(): boolean {
    return this.auth.isTeacher;
  }

  get isAdmin(): boolean {
    return this.auth.isAdmin;
  }

  get isStudent(): boolean {
    return this.auth.isStudent;
  }

  ngOnInit() {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    
    this.api.get(id).subscribe({
      next: (s) => {
        // Ensure subjects array exists (fallback to empty array)
        this.student = {
          ...s,
          subjects: s.subjects || []
        };
        // Initialize editable values from student data (backward compatibility)
        if (s.attendance) {
          this.classesHeld = s.attendance.classes_held;
          this.classesAttended = s.attendance.classes_attended;
        }
        // Initialize subject editing data
        if (this.student.subjects && this.student.subjects.length > 0) {
          this.student.subjects.forEach(subject => {
            this.editingSubjects[subject.id] = {
              classesHeld: subject.classes_held,
              classesAttended: subject.classes_attended,
              marks: subject.marks
            };
            // Load stats for each subject
            this.loadSubjectStats(subject.name);
          });
        }
        // Recalculate with initial values
        this.calculateAdvice();
      },
      error: (err) => {
        console.error('Error loading student:', err);
        if (err.status === 500) {
          alert('Server error (500). The backend may need to be updated. Check backend logs.');
        }
      }
    });
    this.api.risk(id).subscribe({
      next: (r) => this.risk = r,
      error: (err) => {
        console.error('Error loading risk:', err);
        this.risk = {
          risk: 0,
          reasons: ['Risk calculation unavailable']
        };
      }
    });
  }

  onClassesAttendedChange() {
    if (this.classesAttended > this.classesHeld) {
      this.classesAttended = this.classesHeld;
    }
    if (this.classesAttended < 0) {
      this.classesAttended = 0;
    }
    this.calculateAdvice();
    if (this.student && this.student.attendance) {
      this.saveOldAttendance();
    }
  }

  onClassesHeldChange() {
    if (this.classesHeld < 0) {
      this.classesHeld = 0;
    }
    if (this.classesAttended > this.classesHeld) {
      this.classesAttended = this.classesHeld;
    }
    this.calculateAdvice();
    if (this.student && this.student.attendance) {
      this.saveOldAttendance();
    }
  }

  saveOldAttendance() {
    if (!this.student) return;
    this.api.update(this.student.id, {
      attendance: {
        classes_held: this.classesHeld,
        classes_attended: this.classesAttended
      }
    }).subscribe({
      next: (updated) => {
        this.student = updated;
      },
      error: (err) => {
        console.error('Error updating attendance:', err);
      }
    });
  }

  calculateAdvice() {
    if (this.classesHeld <= 0) {
      this.advice = undefined;
      return;
    }
    const required = this.target * (this.classesHeld + this.future) - this.classesAttended;
    this.advice = Math.max(0, Math.ceil(required));
  }

  refreshAdvice(id?: number) {
    this.calculateAdvice();
  }

  get isDebarRisk(): boolean {
    return this.advice !== undefined && this.advice > this.future;
  }

  get isExemptFromDebar(): boolean {
    return this.student?.cgpa !== undefined && this.student.cgpa >= 9.0;
  }

  // Edit student name methods
  startEditName() {
    this.editedName = this.student?.name || '';
    this.editingName = true;
  }

  cancelEditName() {
    this.editingName = false;
    this.editedName = '';
  }

  saveName() {
    if (!this.student || !this.editedName.trim()) return;
    
    this.savingName = true;
    this.api.update(this.student.id, { name: this.editedName.trim() }).subscribe({
      next: (updated) => {
        this.student = updated;
        this.editingName = false;
        this.savingName = false;
      },
      error: (err) => {
        console.error('Error updating student name:', err);
        alert('Failed to update student name.');
        this.savingName = false;
      }
    });
  }

  // Payment management methods
  showAddPaymentForm() {
    this.showAddPayment = true;
    this.newPayment = {
      amount: 0,
      due_date: new Date().toISOString().split('T')[0],
      paid: false,
      note: ''
    };
  }

  cancelAddPayment() {
    this.showAddPayment = false;
    this.newPayment = {
      amount: 0,
      due_date: new Date().toISOString().split('T')[0],
      paid: false,
      note: ''
    };
  }

  savePayment() {
    if (!this.student || !this.newPayment.amount || !this.newPayment.due_date) {
      alert('Please fill in amount and due date');
      return;
    }

    this.savingPayment = true;
    const paymentData = {
      amount: this.newPayment.amount!,
      due_date: this.newPayment.due_date!,
      paid: this.newPayment.paid || false,
      paid_on: this.newPayment.paid_on || null,
      note: this.newPayment.note || null
    };

    this.api.createPayment(this.student.id, paymentData).subscribe({
      next: (payment) => {
        if (this.student) {
          this.student.payments = [...(this.student.payments || []), payment];
        }
        this.showAddPayment = false;
        this.savingPayment = false;
      },
      error: (err) => {
        console.error('Error adding payment:', err);
        alert('Failed to add payment.');
        this.savingPayment = false;
      }
    });
  }

  // Subject management methods
  updateSubjectAttendance(subject: Subject) {
    if (subject.classes_attended > subject.classes_held) {
      subject.classes_attended = subject.classes_held;
    }
    if (subject.classes_attended < 0) {
      subject.classes_attended = 0;
    }
    if (subject.classes_held < 0) {
      subject.classes_held = 0;
    }
    
    this.api.updateSubject(subject.id, {
      classes_held: subject.classes_held,
      classes_attended: subject.classes_attended
    }).subscribe({
      next: (updated) => {
        const index = this.student?.subjects.findIndex(s => s.id === subject.id);
        if (this.student && index !== undefined && index >= 0) {
          this.student.subjects[index] = updated;
        }
      },
      error: (err) => {
        console.error('Error updating subject attendance:', err);
        alert('Failed to update attendance.');
      }
    });
  }

  updateSubjectMarks(subject: Subject) {
    if (subject.marks !== null && subject.marks !== undefined) {
      if (subject.marks < 0) subject.marks = 0;
      if (subject.marks > 100) subject.marks = 100;
    }
    
    this.api.updateSubject(subject.id, {
      marks: subject.marks
    }).subscribe({
      next: (updated) => {
        const index = this.student?.subjects.findIndex(s => s.id === subject.id);
        if (this.student && index !== undefined && index >= 0) {
          this.student.subjects[index] = updated;
        }
        if (this.student) {
          this.api.get(this.student.id).subscribe(s => {
            this.student = s;
          });
        }
      },
      error: (err) => {
        console.error('Error updating subject marks:', err);
        alert('Failed to update marks.');
      }
    });
  }

  calculateSubjectAdvice(subject: Subject) {
    if (subject.classes_held <= 0) return;
    const required = this.target * (subject.classes_held + this.future) - subject.classes_attended;
    const classesNeeded = Math.max(0, Math.ceil(required));
    
    const msg = `Needs to attend ${classesNeeded} of the next ${this.future} classes in ${subject.name} to maintain 75% attendance.`;
    if (classesNeeded > this.future) {
      alert(`⚠️ ${msg} RISK: Required exceeds available classes!`);
    } else {
      alert(msg);
    }
  }

  // Subject expansion/collapse
  toggleSubject(subjectId: number) {
    this.expandedSubjects[subjectId] = !this.expandedSubjects[subjectId];
  }

  isSubjectExpanded(subjectId: number): boolean {
    return this.expandedSubjects[subjectId] === true;
  }

  // Get visible subjects based on user role
  getVisibleSubjects(): Subject[] {
    if (!this.student || !this.student.subjects) return [];
    
    if (this.isTeacher) {
      const teacherSubjects = this.auth.currentUser?.teacher_subjects || [];
      return this.student.subjects.filter(subject => 
        teacherSubjects.some(ts => 
          subject.name.toLowerCase().includes(ts.toLowerCase()) ||
          subject.code?.toLowerCase().includes(ts.toLowerCase())
        )
      );
    }
    
    return this.student.subjects;
  }

  // Load subject statistics
  loadSubjectStats(subjectName: string) {
    if (!this.subjectStats[subjectName]) {
      this.subjectStats[subjectName] = {};
    }
  }

  getSubjectStats(subjectName: string): { average?: number; stdDev?: number } {
    return this.subjectStats[subjectName] || {};
  }

  calculateRequiredForSubject(subject: Subject): number {
    if (subject.classes_held <= 0) return 0;
    const required = this.target * (subject.classes_held + this.future) - subject.classes_attended;
    return Math.max(0, Math.ceil(required));
  }

  isSubjectDebarRisk(subject: Subject): boolean {
    const required = this.calculateRequiredForSubject(subject);
    return required > this.future;
  }

  // Check if user can edit subject (simple version)
  canEditSubject(subject: Subject): boolean {
    // Admin and teachers can edit, students cannot
    return this.isAdmin || this.isTeacher;
  }

  // Format risk reason with special handling for subject marks comparison
  formatRiskReason(reason: string): string {
    if (!reason) return '';
    
    // Check if it's a subject marks comparison (format: "SubjectName: Scored below average (X vs Y average)")
    const marksComparisonPattern = /^([^:]+):\s*(.+)$/;
    const match = reason.match(marksComparisonPattern);
    
    if (match) {
      const subjectName = match[1].trim();
      const details = match[2].trim();
      
      // Check if it contains marks comparison indicators
      if (details.includes('below average') || details.includes('vs') || details.includes('average')) {
        // Highlight subject name and format nicely
        return `<strong class="text-primary">${this.escapeHtml(subjectName)}</strong>: <span class="text-danger">${this.escapeHtml(details)}</span>`;
      }
    }
    
    // For AI predictions, add special styling
    if (reason.toLowerCase().includes('ai') || reason.toLowerCase().includes('predicted')) {
      return `<span class="text-info">🤖 ${this.escapeHtml(reason)}</span>`;
    }
    
    // For attendance warnings
    if (reason.toLowerCase().includes('attendance') || reason.toLowerCase().includes('low attendance')) {
      return `<span class="text-warning">📅 ${this.escapeHtml(reason)}</span>`;
    }
    
    // For payment warnings
    if (reason.toLowerCase().includes('payment') || reason.toLowerCase().includes('overdue')) {
      return `<span class="text-danger">💰 ${this.escapeHtml(reason)}</span>`;
    }
    
    // Default formatting
    return this.escapeHtml(reason);
  }

  // Escape HTML to prevent XSS
  private escapeHtml(text: string): string {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  // Get badge class based on risk score
  getRiskBadgeClass(risk: number): string {
    if (risk >= 70) return 'bg-danger';
    if (risk >= 50) return 'bg-warning';
    if (risk >= 30) return 'bg-info';
    return 'bg-success';
  }
}