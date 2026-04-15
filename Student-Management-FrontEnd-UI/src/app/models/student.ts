import { Payment } from './payment';
import { Subject } from './subject';

export interface Student {
  id: number;
  student_id: string;
  name: string;
  email: string;
  course: string;
  cgpa?: number;
  subjects?: Subject[];
  payments: Payment[];
  attendance?: { classes_held: number; classes_attended: number };
  attendance_needed?: number;
  attendance_percent?: number;
  overall_attendance?: number;  // New field
  worst_subject_attendance?: number;  // New field
}
