import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Citation {
  section_number: string;
  section_heading: string;
  act_version: string;
  source_url: string;
  excerpt: string;
}

export interface AskRequest {
  question: string;
  assessment_year?: string;
  regime_hint?: 'old' | 'new' | null;
}

export interface AskResponse {
  question: string;
  answer: string;
  citations: Citation[];
  rule_engine_used: boolean;
  disclaimer: string;
  sub_queries: string[];
}

export interface RegimeCompareRequest {
  gross_total_income: number;
  claimed_deductions: Record<string, number>;
  assessment_year: string;
  age_category: 'below_60' | 'senior_60_80' | 'super_senior_80';
  is_salaried: boolean;
}

export interface SlabBand {
  lower: number;
  upper: number | null;
  rate: number;
  taxable_in_band: number;
  tax_in_band: number;
}

export interface RegimeTaxDetail {
  regime: string;
  taxable_income: number;
  tax_before_rebate: number;
  rebate_87a: number;
  tax_after_rebate: number;
  surcharge: number;
  cess: number;
  total_tax: number;
  slab_breakdown: SlabBand[];
  rules_applied: string[];
}

export interface RegimeCompareResponse {
  old: RegimeTaxDetail;
  new: RegimeTaxDetail;
  lower_regime: 'old' | 'new';
  tax_saving: number;  // pre-computed by rule engine — never derive in frontend
  disclaimer: string;
}

@Injectable({ providedIn: 'root' })
export class TaxApiService {
  private readonly base = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  ask(req: AskRequest): Observable<AskResponse> {
    return this.http.post<AskResponse>(`${this.base}/ask`, req);
  }

  compareRegime(req: RegimeCompareRequest): Observable<RegimeCompareResponse> {
    return this.http.post<RegimeCompareResponse>(`${this.base}/compare-regime`, req);
  }

  health(): Observable<{ status: string; llm_available: boolean }> {
    return this.http.get<{ status: string; llm_available: boolean }>(`${this.base}/health`);
  }
}
