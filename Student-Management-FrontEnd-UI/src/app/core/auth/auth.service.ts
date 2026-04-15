import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, of, throwError } from 'rxjs';
import { tap, catchError } from 'rxjs/operators';
import { environment } from '../../../environments/environment';

export interface UserProfile {
  id: number;
  username: string;
  email?: string;
  is_staff: boolean;
  is_teacher?: boolean;
  teacher_subjects?: string[];
  // Additional fields from the actual backend response
  is_student?: boolean;
  student_id?: string;
  name?: string;
  teacher_name?: string;
  subjects?: string[];
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private tokenKey = 'jwt';
  private userKey = 'user_profile';
  private userProfile?: UserProfile;

  constructor(private http: HttpClient, private router: Router) {
    // Load user profile from localStorage on init
    const stored = localStorage.getItem(this.userKey);
    if (stored) {
      try {
        this.userProfile = JSON.parse(stored);
      } catch (e) {
        console.error('Error parsing stored user profile:', e);
      }
    }
  }

  login(username: string, password: string) {
    const body = { username, password };
    const headers = new HttpHeaders({
      'Content-Type': 'application/json'
    });

    console.log('Login request:', {
      url: `${environment.apiBase}/auth/token/`,
      body: { username: username, password: '***' }, // Don't log password
      headers: headers.keys()
    });
    console.log('Login request body (actual):', JSON.stringify(body));

    return this.http.post<{ access: string; refresh: string }>(
      `${environment.apiBase}/auth/token/`,
      body,
      { headers }
    ).pipe(
      tap(res => {
        console.log('Login successful, token received');
        localStorage.setItem(this.tokenKey, res.access);
        localStorage.setItem('username', username); // Store username for fallback
        // Fetch user profile after successful login
        this.fetchUserProfile().subscribe();
      }),
      catchError(error => {
        console.error('Login error - Full details:', {
          status: error.status,
          statusText: error.statusText,
          message: error.message,
          errorResponse: error.error,
          errorResponseString: JSON.stringify(error.error, null, 2),
          fullError: error
        });
        return throwError(() => error);
      })
    );
  }

  fetchUserProfile(): Observable<UserProfile> {
    const headers = new HttpHeaders({
      'Authorization': `Bearer ${this.token}`
    });

    // Use the correct endpoint that exists in your backend
    return this.http.get<UserProfile>(`${environment.apiBase}/students/profile/`, { headers }).pipe(
      tap(profile => {
        // Map the backend response to our UserProfile interface
        const mappedProfile: UserProfile = {
          id: 0, // Backend doesn't provide ID in profile endpoint
          username: profile.username,
          email: profile.email,
          is_staff: profile.is_staff,
          is_teacher: profile.is_teacher,
          teacher_subjects: profile.subjects, // Map subjects to teacher_subjects
          is_student: profile.is_student,
          student_id: profile.student_id,
          name: profile.name,
          teacher_name: profile.teacher_name
        };
        
        this.userProfile = mappedProfile;
        localStorage.setItem(this.userKey, JSON.stringify(mappedProfile));
        console.log('User profile loaded from backend:', mappedProfile);
      }),
      catchError(err => {
        // If profile endpoint fails, try to infer user type from username
        console.warn('Profile endpoint not available, inferring from username');
        const username = localStorage.getItem('username') || '';
        const inferredProfile = this.inferUserType(username);
        this.userProfile = inferredProfile;
        localStorage.setItem(this.userKey, JSON.stringify(inferredProfile));
        return of(inferredProfile);
      })
    );
  }

  private inferUserType(username: string): UserProfile {
    // Infer user type from username pattern
    const isTeacher = username.startsWith('teacher_');
    const isAdmin = username === 'admin';
    
    return {
      id: 0,
      username: username,
      is_staff: isAdmin,
      is_teacher: isTeacher,
      teacher_subjects: isTeacher ? [username.replace('teacher_', '')] : undefined
    };
  }

  logout(): void {
    // Clear token and user data
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.userKey);
    localStorage.removeItem('username');
    this.userProfile = undefined;
    
    // Redirect to login
    this.router.navigate(['/login']).then(() => {
      console.log('Logged out successfully');
    });
  }

  get token(): string {
    return localStorage.getItem(this.tokenKey) ?? '';
  }

  get isLoggedIn(): boolean {
    return !!this.token;
  }

  get currentUser(): UserProfile | undefined {
    return this.userProfile;
  }

  get isAdmin(): boolean {
    return this.userProfile?.is_staff === true;
  }

  get isTeacher(): boolean {
    // Use both the inferred flag and check if teacher_subjects exist
    return this.userProfile?.is_teacher === true || 
           (this.userProfile?.teacher_subjects && this.userProfile.teacher_subjects.length > 0);
  }

  get isStudent(): boolean {
    // Student if not admin and not teacher
    return !this.isAdmin && !this.isTeacher;
  }

  get userType(): 'admin' | 'teacher' | 'student' {
    if (this.isAdmin) return 'admin';
    if (this.isTeacher) return 'teacher';
    return 'student';
  }

  // Helper to get teacher subjects safely
  get teacherSubjects(): string[] {
    return this.userProfile?.teacher_subjects || [];
  }
}