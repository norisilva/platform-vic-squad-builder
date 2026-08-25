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

  readonly totalSteps = 4;
  currentStep = signal(1);

  targetType = signal('project');
  targetProject = signal('');
  agentSelection = signal('1');
  repoUrl = signal('https://github.com/norisilva/squad-consultor');

  statusMessage = signal('');
  isLoading = signal(false);

  showOnboarding = signal(false);
  commandCopied = signal(false);

  readonly quickStartCommand = 'quero montar uma squad nova, use o agente squad-triagem';

  nextStep() {
    this.currentStep.update(s => Math.min(s + 1, this.totalSteps));
  }

  prevStep() {
    this.currentStep.update(s => Math.max(s - 1, 1));
  }

  goToStep(step: number) {
    this.currentStep.set(step);
  }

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
        if (res.status === 'success') {
          this.showOnboarding.set(true);
        }
      },
      error: (err) => {
        this.statusMessage.set('Erro na instalação: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }

  uninstall() {
    this.isLoading.set(true);
    this.statusMessage.set('Desinstalando...');
    this.showOnboarding.set(false);
    const body = {
      destino: this.targetType() === 'global' ? 'global' : this.targetProject()
    };
    this.http.post<any>(this.getApiUrl('uninstall'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.statusMessage.set('Erro na desinstalação: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }

  openInEditor() {
    this.isLoading.set(true);
    this.statusMessage.set('Abrindo no VS Code...');
    const body = { destino: this.targetProject() };
    this.http.post<any>(this.getApiUrl('open-editor'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
      },
      error: (err) => {
        this.statusMessage.set('Não consegui abrir o VS Code: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }

  copyQuickStartCommand() {
    navigator.clipboard.writeText(this.quickStartCommand).then(() => {
      this.commandCopied.set(true);
      setTimeout(() => this.commandCopied.set(false), 2000);
    });
  }

  skipOnboarding() {
    this.showOnboarding.set(false);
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
        this.statusMessage.set('Erro na atualização: ' + err.message);
        this.isLoading.set(false);
      }
    });
  }
}
