export interface Payment {
  id: number;
  amount: number;
  due_date: string;   // ISO date
  paid: boolean;
  paid_on?: string | null;
  note?: string | null;
}
