import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  TaxApiService,
  RegimeCompareRequest,
  RegimeCompareResponse,
} from '../tax-api.service';

@Component({
  selector: 'app-regime-compare',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './regime-compare.component.html',
  styleUrls: ['./regime-compare.component.css'],
})
export class RegimeCompareComponent {
  income = 1_000_000;
  c80c = 0;
  c80d = 0;
  cNps = 0;
  assessmentYear = 'AY2025-26';
  ageCat: 'below_60' | 'senior_60_80' | 'super_senior_80' = 'below_60';

  result: RegimeCompareResponse | null = null;
  loading = false;
  error = '';

  constructor(private api: TaxApiService) {}

  compare(): void {
    this.error = '';
    this.loading = true;
    this.result = null;

    const claimed: Record<string, number> = {};
    if (this.c80c > 0) claimed['80C'] = this.c80c;
    if (this.c80d > 0) claimed['80D'] = this.c80d;
    if (this.cNps > 0) claimed['80CCD_1B'] = this.cNps;

    const req: RegimeCompareRequest = {
      gross_total_income: this.income,
      claimed_deductions: claimed,
      assessment_year: this.assessmentYear,
      age_category: this.ageCat,
      is_salaried: true,
    };

    this.api.compareRegime(req).subscribe({
      next: (r) => {
        this.result = r;
        this.loading = false;
      },
      error: (err) => {
        this.error = err?.error?.detail || 'API error. Is the server running?';
        this.loading = false;
      },
    });
  }

  formatINR(n: number): string {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(n);
  }
}
