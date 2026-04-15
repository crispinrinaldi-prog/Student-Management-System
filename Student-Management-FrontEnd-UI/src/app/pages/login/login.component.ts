import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../../core/auth/auth.service';
import { HttpErrorResponse } from '@angular/common/http';

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html'
})
export class LoginComponent {
  username = '';
  password = '';
  loading = false;
  error = '';

  constructor(private auth: AuthService, private router: Router) {}

  submit() {
    this.loading = true;
    this.error = '';
    
    console.log('Attempting login with username:', this.username);
    
    this.auth.login(this.username, this.password).subscribe({
      next: () => {
        console.log('Login successful, navigating based on user type');
        localStorage.setItem('username', this.username); // Store for inference if needed
        
        // Wait a bit for profile to load, then navigate
        setTimeout(() => {
          const userType = this.auth.userType;
          if (userType === 'admin') {
            this.router.navigate(['/students']);
          } else if (userType === 'teacher') {
            this.router.navigate(['/teacher']);
          } else {
            // Student - navigate to their own profile or students list
            this.router.navigate(['/students']);
          }
        }, 500);
      },
      error: (error: HttpErrorResponse) => {
        console.error('Login component error - Full error object:', error);
        console.error('Login component error - Error.error (Django response):', error.error);
        console.error('Login component error - Error.error as JSON:', JSON.stringify(error.error, null, 2));
        this.loading = false;
        
        // Extract error message from response - Django SimpleJWT typically uses 'detail' field
        if (error.status === 401) {
          if (error.error?.detail) {
            this.error = error.error.detail;
          } else if (error.error?.non_field_errors && Array.isArray(error.error.non_field_errors)) {
            this.error = error.error.non_field_errors[0];
          } else if (typeof error.error === 'string') {
            this.error = error.error;
          } else {
            this.error = 'Invalid username or password. Please check your credentials.';
          }
        } else if (error.status === 0) {
          // Connection refused or CORS preflight failure
          if (error.message?.includes('ERR_CONNECTION_REFUSED')) {
            this.error = 'Cannot connect to backend server. Please ensure Django is running at http://127.0.0.1:8000';
          } else if (error.message?.includes('CORS')) {
            this.error = 'CORS error: Backend may not be allowing requests from this origin. Check CORS settings.';
          } else {
            this.error = 'Network error: Cannot reach backend server. Check if Django is running at http://127.0.0.1:8000';
          }
        } else if (error.error?.non_field_errors) {
          this.error = error.error.non_field_errors[0];
        } else {
          this.error = error.error?.message || error.message || 'Login failed. Please try again.';
        }
      }
    });
  }
}
