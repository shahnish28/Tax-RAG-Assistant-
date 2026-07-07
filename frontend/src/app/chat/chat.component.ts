import { Component, ElementRef, ViewChild } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { TaxApiService, AskResponse, Citation } from '../tax-api.service';

interface Message {
  role: 'user' | 'assistant';
  text: string;
  citations?: Citation[];
  ruleEngineUsed?: boolean;
  subQueries?: string[];
  expandedCitation?: string | null;
}

@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.css'],
})
export class ChatComponent {
  @ViewChild('bottom') bottom!: ElementRef;

  messages: Message[] = [];
  question = '';
  loading = false;
  regimeHint: 'old' | 'new' | null = null;
  assessmentYear = 'AY2025-26';

  constructor(private api: TaxApiService) {}

  send(): void {
    const q = this.question.trim();
    if (!q || this.loading) return;

    this.messages.push({ role: 'user', text: q });
    this.question = '';
    this.loading = true;

    this.api
      .ask({ question: q, regime_hint: this.regimeHint, assessment_year: this.assessmentYear })
      .subscribe({
        next: (resp: AskResponse) => {
          this.messages.push({
            role: 'assistant',
            text: resp.answer,
            citations: resp.citations,
            ruleEngineUsed: resp.rule_engine_used,
            subQueries: resp.sub_queries,
            expandedCitation: null,
          });
          this.loading = false;
          setTimeout(() => this.bottom?.nativeElement?.scrollIntoView({ behavior: 'smooth' }), 50);
        },
        error: () => {
          this.messages.push({
            role: 'assistant',
            text: 'Could not reach the API. Make sure the FastAPI server is running on port 8000.',
          });
          this.loading = false;
        },
      });
  }

  toggleCitation(msg: Message, sec: string): void {
    msg.expandedCitation = msg.expandedCitation === sec ? null : sec;
  }

  onEnter(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.send();
    }
  }
}
