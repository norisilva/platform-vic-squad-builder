import { Component, signal, computed, inject, ViewChild, ElementRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';

// Zumbido grave de inicializacao, tocado uma vez ao sair da tela "O Desafio".
// Curto e embutido em base64 pra nao depender de asset externo nem de rede.
const INTRO_SFX_BASE64 = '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';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule, CommonModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  private http = inject(HttpClient);

  @ViewChild('logTerminal') logTerminal?: ElementRef<HTMLElement>;
  @ViewChild('sovereignNote') sovereignNote?: ElementRef<HTMLElement>;

  readonly totalSteps = 4;
  currentStep = signal(1);

  targetType = signal('project');
  targetProject = signal('');

  // Exemplos ilustrativos da arvore de pastas na etapa "Calado do Navio".
  // Puramente cosmetico, nao restringe nem valida o caminho digitado pelo
  // usuario, so ajuda a comunicar que a fabrica serve qualquer arquitetura.
  readonly archExamples = [
    {
      label: 'Microsserviços',
      root: 'fabrica-vendas/',
      note: 'instale aqui',
      branches: ['microservice-pagamentos/', 'microservice-carrinho/']
    },
    {
      label: 'Dados (Python / Jupyter)',
      root: 'fabrica-dados/',
      note: 'instale aqui',
      branches: ['notebooks/', 'pipelines/', 'src/']
    },
    {
      label: 'Monólito',
      root: 'sistema-erp/',
      note: 'instale aqui',
      branches: ['app/', 'config/', 'tests/']
    },
    {
      label: 'Jogos',
      root: 'estudio-jogo/',
      note: 'instale aqui',
      branches: ['assets/', 'scripts/', 'builds/']
    }
  ];
  archExampleIndex = signal(0);
  activeArchExample = computed(() => this.archExamples[this.archExampleIndex()]);

  // SPEC-067. Copia editavel das pastas filhas do exemplo ativo, o
  // operador pode renomear mas o esqueleto, raiz mais a mesma
  // quantidade de pastas, fica fixo. Reseta ao trocar de aba.
  editableBranches = signal<string[]>([...this.archExamples[0].branches]);
  creatingStructure = signal(false);
  structureMessage = signal('');

  selectArchExample(i: number) {
    this.archExampleIndex.set(i);
    this.editableBranches.set([...this.archExamples[i].branches]);
    this.structureMessage.set('');
  }

  trackByIndex(index: number) {
    // Sem isso o *ngFor compara os itens por valor, cada tecla troca a
    // string do indice e o Angular destroi e recria o <input>, tirando
    // o foco a cada letra digitada.
    return index;
  }

  updateBranchName(i: number, valor: string) {
    const atual = [...this.editableBranches()];
    atual[i] = valor;
    this.editableBranches.set(atual);
  }

  agentSelection = signal('1');
  repoUrl = signal('https://github.com/norisilva/squad-consultor');

  statusMessage = signal('');
  isLoading = signal(false);
  isSelectingFolder = signal(false);
  requirementsInstalled = signal(false);

  // Caixa sys.log fica grudada no topo enquanto pinLog() nao expira.
  // logPinned sobrevive ao fim da acao de proposito, dando tempo do
  // operador ler o resultado antes de voltar sozinho.
  logPinned = signal(false);
  private unpinTimer?: ReturnType<typeof setTimeout>;
  private readonly UNPIN_DELAY_MS = 20000;

  private scrollToLog() {
    setTimeout(() => {
      this.logTerminal?.nativeElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }

  private pinLog() {
    if (this.unpinTimer) {
      clearTimeout(this.unpinTimer);
      this.unpinTimer = undefined;
    }
    this.logPinned.set(true);
    this.scrollToLog();
  }

  private scheduleUnpin() {
    if (this.unpinTimer) {
      clearTimeout(this.unpinTimer);
    }
    this.unpinTimer = setTimeout(() => this.backToTop(), this.UNPIN_DELAY_MS);
  }

  backToTop() {
    if (this.unpinTimer) {
      clearTimeout(this.unpinTimer);
      this.unpinTimer = undefined;
    }
    this.logPinned.set(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // Aceite explicito do aviso de soberania humana antes de abrir o VS
  // Code. Sem isso o operador pode nunca ler o card, so avisar nao
  // bastava, precisa confirmar que entendeu.
  sovereignAcknowledged = signal(false);

  private scrollToSovereignNote() {
    setTimeout(() => {
      this.sovereignNote?.nativeElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }

  showOnboarding = signal(false);
  commandCopied = signal(false);

  // SPEC-066, card de ambiente do painel pos-instalacao. envStatus fica
  // null ate a primeira checagem, a UI trata isso como "ainda nao sei".
  envStatus = signal<{ pip: boolean; gh: boolean; github_auth: boolean } | null>(null);
  envChecking = signal(false);
  envMessage = signal('');
  githubTokenInput = signal('');
  githubOptOut = signal(false);

  // Teste de fogo e abertura no VS Code so liberam com pip presente e,
  // GitHub autenticado ou a opcao explicita de nao usar o GitHub CLI
  // agora marcada. Sem isso o operador chega no chat com o ambiente
  // quebrado sem saber.
  ambienteOk = computed(() => {
    const env = this.envStatus();
    if (!env) return false;
    return env.pip && (env.github_auth || this.githubOptOut());
  });

  // Se o gh auth status ja confirmou, o campo de token e o opt-out nao
  // servem pra nada, escondidos pra nao pedir uma acao desnecessaria.
  githubAuthConfirmed = computed(() => this.envStatus()?.github_auth === true);

  // Card de ambiente comeca expandido, precisa da primeira checagem.
  // Some sozinho quando os tres itens vem verdes, o operador ainda pode
  // reabrir a hora que quiser pelo chevron no cabecalho do card.
  envAllGood = computed(() => {
    const env = this.envStatus();
    return !!env && env.pip && env.gh && env.github_auth;
  });
  envExpanded = signal(true);

  readonly introSfxSrc = 'data:audio/wav;base64,' + INTRO_SFX_BASE64;
  readonly quickStartCommand = 'quero montar uma squad nova do zero, use o agente squad-triagem';

  nextStep() {
    this.currentStep.update(s => Math.min(s + 1, this.totalSteps));
  }

  // O <video> so tem loop nativo infinito, sem contagem. Toca sozinho
  // no autoplay, ai cada 'ended' conta como mais uma repeticao, ate
  // fechar tres no total, depois para no ultimo quadro.
  private introVideoPlays = 1;
  private readonly INTRO_VIDEO_MAX_PLAYS = 3;

  replayIntroVideo(video: HTMLVideoElement) {
    this.introVideoPlays++;
    if (this.introVideoPlays <= this.INTRO_VIDEO_MAX_PLAYS) {
      video.currentTime = 0;
      video.play().catch(() => { });
    }
  }

  advanceFromIntro(audioEl: HTMLAudioElement) {
    // Toca o zumbido de abertura ao sair de "O Desafio", nunca bloqueia
    // o avanco de etapa se o navegador recusar o autoplay.
    try {
      audioEl.currentTime = 0;
      audioEl.play().catch(() => { });
    } catch {
      // ambiente sem suporte a audio, segue o fluxo normal
    }
    this.nextStep();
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

  missingProjectPath() {
    // Perfil Global nao depende de uma pasta, so bloqueia quando o alvo
    // e Projeto Especifico e o campo de caminho ainda esta vazio.
    return this.targetType() === 'project' && !this.targetProject().trim();
  }

  selectFolder() {
    this.isSelectingFolder.set(true);
    this.http.get<any>(this.getApiUrl('select-folder')).subscribe({
      next: (res) => {
        this.isSelectingFolder.set(false);
        if (res && res.path) {
          this.targetProject.set(res.path);
        }
      },
      error: () => {
        this.isSelectingFolder.set(false);
      }
    });
  }

  createProposedStructure() {
    if (this.missingProjectPath()) {
      this.structureMessage.set('Preencha o Caminho da Fábrica antes de criar a estrutura.');
      return;
    }
    this.creatingStructure.set(true);
    this.structureMessage.set('Criando estrutura...');
    const body = {
      destino: this.targetProject(),
      pastas: this.editableBranches()
    };
    this.http.post<any>(this.getApiUrl('create-structure'), body).subscribe({
      next: (res) => {
        this.structureMessage.set(res.message);
        this.creatingStructure.set(false);
      },
      error: (err) => {
        this.structureMessage.set('Erro ao criar a estrutura, ' + err.message);
        this.creatingStructure.set(false);
      }
    });
  }

  install() {
    if (this.missingProjectPath()) {
      this.statusMessage.set('Selecione a pasta da fábrica antes de instalar.');
      return;
    }
    this.isLoading.set(true);
    this.statusMessage.set('Instalando...');
    this.pinLog();
    const body = {
      destino: this.targetType() === 'global' ? 'global' : this.targetProject(),
      agentes: this.agentSelection()
    };
    this.http.post<any>(this.getApiUrl('install'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
        if (res.status === 'success') {
          this.showOnboarding.set(true);
          this.checkEnv();
        }
      },
      error: (err) => {
        this.statusMessage.set('Erro na instalação: ' + err.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      }
    });
  }

  uninstall() {
    if (this.missingProjectPath()) {
      this.statusMessage.set('Selecione a pasta da fábrica antes de desinstalar.');
      return;
    }
    this.isLoading.set(true);
    this.statusMessage.set('Desinstalando...');
    this.pinLog();
    this.showOnboarding.set(false);
    const body = {
      destino: this.targetType() === 'global' ? 'global' : this.targetProject()
    };
    this.http.post<any>(this.getApiUrl('uninstall'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      },
      error: (err) => {
        this.statusMessage.set('Erro na desinstalação: ' + err.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      }
    });
  }

  openInEditor() {
    if (!this.sovereignAcknowledged()) {
      this.scrollToSovereignNote();
      return;
    }
    this.isLoading.set(true);
    this.statusMessage.set('Abrindo no VS Code...');
    this.pinLog();
    const body = { destino: this.targetProject() };
    this.http.post<any>(this.getApiUrl('open-editor'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      },
      error: (err) => {
        this.statusMessage.set('Não consegui abrir o VS Code: ' + err.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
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

  // SPEC-066, card de ambiente. checkEnv le o estado sem instalar nada,
  // installRequirements e saveGithubToken reusam statusMessage e o
  // painel terminal existente pra mostrar o resultado.
  checkEnv() {
    this.envChecking.set(true);
    this.http.get<any>(this.getApiUrl('env-status')).subscribe({
      next: (res) => {
        this.envChecking.set(false);
        if (!res?.error) {
          this.envStatus.set(res);
          this.envExpanded.set(!this.envAllGood());
        }
      },
      error: () => {
        this.envChecking.set(false);
      }
    });
  }

  installRequirements() {
    this.isLoading.set(true);
    this.statusMessage.set('Instalando dependencias do projeto...');
    this.pinLog();
    this.http.post<any>(this.getApiUrl('install-requirements'), {}).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
        if (res.status === 'success') {
          this.requirementsInstalled.set(true);
          this.checkEnv();
        }
      },
      error: (err) => {
        this.statusMessage.set('Erro ao instalar dependencias, ' + err.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      }
    });
  }

  saveGithubToken() {
    const token = this.githubTokenInput().trim();
    if (!token) {
      this.envMessage.set('Cole o token antes de salvar.');
      return;
    }
    this.isLoading.set(true);
    this.envMessage.set('Salvando token...');
    this.http.post<any>(this.getApiUrl('set-github-token'), { token }).subscribe({
      next: (res) => {
        this.envMessage.set(res.message);
        this.isLoading.set(false);
        if (res.status === 'success') {
          this.githubTokenInput.set('');
          this.checkEnv();
        }
      },
      error: (err) => {
        this.envMessage.set('Erro ao salvar o token, ' + err.message);
        this.isLoading.set(false);
      }
    });
  }

  update() {
    this.isLoading.set(true);
    this.statusMessage.set('Atualizando...');
    this.pinLog();
    const body = {
      repo_url: this.repoUrl()
    };
    this.http.post<any>(this.getApiUrl('update'), body).subscribe({
      next: (res) => {
        this.statusMessage.set(res.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      },
      error: (err) => {
        this.statusMessage.set('Erro na atualização: ' + err.message);
        this.isLoading.set(false);
        this.scheduleUnpin();
      }
    });
  }
}
