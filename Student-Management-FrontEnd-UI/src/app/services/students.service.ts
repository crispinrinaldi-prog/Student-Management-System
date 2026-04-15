import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { Student } from '../models/student';
import { Payment } from '../models/payment';
import { Subject } from '../models/subject';

@Injectable({ providedIn: 'root' })
export class StudentsService {
  constructor(private http: HttpClient) {}

  list(future = 10, target = 0.75) {
    const params = new HttpParams().set('future_classes', String(future)).set('target', String(target));
    return this.http.get<Student[]>(`${environment.apiBase}/students/`, { params });
  }

  get(id: number) {
    return this.http.get<Student>(`${environment.apiBase}/students/${id}/`);
  }

  advice(id: number, future = 10, target = 0.75) {
    const params = { future_classes: future.toString(), target: target.toString() };
    return this.http.get<{ classes_needed: number }>(
      `${environment.apiBase}/students/${id}/attendance_projection/`, { params }
    );
  }

  risk(id: number) {
    return this.http.get<{ risk: number; reasons: string[] }>(`${environment.apiBase}/students/${id}/risk/`);
  }

  // Update student (name, email, course, etc.)
  update(id: number, data: Partial<Student>) {
    return this.http.patch<Student>(`${environment.apiBase}/students/${id}/`, data);
  }

  // Payment management
  getPayments(id: number) {
    return this.http.get<Payment[]>(`${environment.apiBase}/students/${id}/payments/`);
  }

  createPayment(id: number, payment: Omit<Payment, 'id'>) {
    return this.http.post<Payment>(`${environment.apiBase}/students/${id}/payments/`, payment);
  }

  updatePayment(paymentId: number, payment: Partial<Payment>) {
    return this.http.patch<Payment>(`${environment.apiBase}/payments/${paymentId}/`, payment);
  }

  // Student creation (admin)
  createStudent(student: Partial<Student>) {
    const studentData = {
      ...student,
      create_default_subjects: true
    };
    return this.http.post<Student>(`${environment.apiBase}/students/`, studentData);
  }

  // Subject management
  getSubjects(studentId: number) {
    return this.http.get<Subject[]>(`${environment.apiBase}/students/${studentId}/subjects/`);
  }

  createSubject(studentId: number, subject: Partial<Subject>) {
    return this.http.post<Subject>(`${environment.apiBase}/students/${studentId}/subjects/`, subject);
  }

  updateSubject(subjectId: number, subject: Partial<Subject>) {
    return this.http.patch<Subject>(`${environment.apiBase}/subjects/${subjectId}/`, subject);
  }
}
