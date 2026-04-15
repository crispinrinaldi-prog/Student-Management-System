import { BrowserModule } from '@angular/platform-browser';
import { NgModule } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';   // <-- add this
import { HttpClientModule } from '@angular/common/http';

import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';

// your components
import { LoginComponent } from './pages/login/login.component';
import { StudentsListComponent } from './pages/students-list/students-list.component';
import { StudentDetailComponent } from './pages/student-detail/student-detail.component';
import { TeacherComponent } from './pages/teacher/teacher.component';

import { HTTP_INTERCEPTORS } from '@angular/common/http';
import { AuthInterceptor } from './core/auth/auth.interceptor';

@NgModule({
  declarations: [
    AppComponent,
    LoginComponent,
    StudentsListComponent,
    StudentDetailComponent,
    TeacherComponent
  ],
  imports: [
    BrowserModule,
    AppRoutingModule,
    HttpClientModule,
    FormsModule,              // <-- add this
    ReactiveFormsModule       // <-- and this (optional but good)
  ],
  providers: [{ provide: HTTP_INTERCEPTORS, useClass: AuthInterceptor, multi: true }],
  bootstrap: [AppComponent]
})
export class AppModule { }
