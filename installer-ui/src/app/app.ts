import { Component, signal, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule, CommonModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  private http = inject(HttpClient);
  
  targetType = signal('global');
  targetProject = signal('');
  agentSelection = signal('1');
  repoUrl = signal('https://github.com/norisilva/squad-consultor');
  
  statusMessage = signal('');
  isLoading = signal(false);

  private getApiUrl(endpoint: string) {
    return `http://localhost:8000/api/${endpoint}`;
  }

  install() {
    this.isLoading.set(true);
    this.statusMessage.set('Instalando...');
    const body = {
      destino: this.targetType() === 'global' ? 'global' : this.targetProject(),
      agentes: this.agentSelection()
    };
    this.http.post<any>(this.getApiUrl('install'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.statusMessage.set('Erro na instalacao: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }

  uninstall() {
    this.isLoading.set(true);
    this.statusMessage.set('Desinstalando...');
    const body = {
      destino: this.targetType() === 'global' ? 'global' : this.targetProject()
    };
    this.http.post<any>(this.getApiUrl('uninstall'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.statusMessage.set('Erro na desinstalacao: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }

  update() {
    this.isLoading.set(true);
    this.statusMessage.set('Atualizando...');
    const body = {
      repo_url: this.repoUrl()
    };
    this.http.post<any>(this.getApiUrl('update'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.statusMessage.set('Erro na atualizacao: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }
}
