// Mock data for unbuilt modules — same as the prototype's DATA, but only used
// where a real API doesn't exist yet (AI brain, doc vault, billing analytics).

const MOCK = (() => {
  const conversations = [
    { id: 'w1', client: 'Meera Patel', firm: 'Patel Pharmaceuticals', last: 'Sent. GSTR-1 challan attached ✓', time: '2m', unread: 0, pinned: true, avatar: 'c2', online: true },
    { id: 'w2', client: 'Rakesh Sharma', firm: 'Sharma Textiles', last: 'Can you share August bank statement?', time: '14m', unread: 2, avatar: 'c1' },
    { id: 'w3', client: 'Hiren Thakkar', firm: 'Rajkot Traders', last: 'TDS rate consultancy fees?', time: '38m', unread: 1, avatar: 'c3', bot: true },
    { id: 'w4', client: 'Jayesh Mehta', firm: 'Mehta Jewellers', last: 'Thank you. Payment done.', time: '2h', unread: 0, avatar: 'c4' },
    { id: 'w5', client: 'Dharmesh Vora', firm: 'Vora Logistics', last: '⚠ Reminder: Invoice #4421 overdue (12 days)', time: '3h', unread: 0, avatar: 'c5' },
    { id: 'w6', client: 'Nirav Shah', firm: 'Shree Balaji', last: 'Okay, will send by Monday', time: 'Yesterday', unread: 0, avatar: 'c6' },
    { id: 'w7', client: 'Bhavin Modi', firm: 'Modi Construction', last: 'Purchase invoices sent in 2 parts', time: 'Yesterday', unread: 0, avatar: 'c8' },
  ];

  const messages = [
    { from: 'in', text: 'Namaste Rakesh ji 🙏\n\nThis is a friendly reminder from Kyzen for Sharma Textiles:\n\n📋 *GSTR-3B for Aug 2025* is due on *20 Sep 2025* (5 days).\n\nPlease share the following by 17 Sep:\n• Sales register (August)\n• Purchase register\n• Bank statement', time: '10:14 AM', bot: true },
    { from: 'out', text: 'Bank statement toh bhej diya tha pichhle hafte. Dobara chahiye?', time: '10:22 AM' },
    { from: 'in', text: "Let me check — I'll confirm in a moment.", time: '10:22 AM', bot: true },
    { from: 'in', text: "✓ Found it — Bank statement for July 2025 was received on 8 Sep.\n\nFor Aug GSTR-3B we need *August's* bank statement. Can you share it today?", time: '10:23 AM', bot: true },
    { from: 'out', text: 'Acha, August chahiye. Bhejta hu.', time: '10:31 AM' },
    { from: 'out', text: '[Document] HDFC_Aug2025.pdf', time: '11:08 AM', doc: 'HDFC_Aug2025.pdf' },
    { from: 'in', text: '✓ Received. Auto-validated:\n• Account: HDFC XX4421\n• Period: 01-Aug to 31-Aug ✓\n• 47 transactions\n• Total credits: ₹18.4L\n\nFiled under Sharma Textiles → FY25-26 → GST → Aug. Your CA will be notified. 📁', time: '11:08 AM', bot: true },
  ];

  const activity = [
    { t: '2 min ago', type: 'doc', text: 'Meera Patel shared GSTR-1 Challan', client: 'Patel Pharmaceuticals', status: 'auto-validated' },
    { t: '14 min ago', type: 'msg', text: 'Query: "TDS rate for consultancy 10% ya 2%?"', client: 'Rajkot Traders', status: 'AI answered' },
    { t: '38 min ago', type: 'remind', text: 'GSTR-3B reminder sent to 24 clients', client: null, status: 'delivered' },
    { t: '1 hr ago', type: 'doc', text: 'Bank statement uploaded · Aug 2025', client: 'Sharma Textiles', status: 'pending review' },
    { t: '2 hr ago', type: 'file', text: 'GSTR-1 filed · ARN: AA240925111987K', client: 'Mehta Jewellers', status: 'confirmed' },
    { t: '3 hr ago', type: 'msg', text: 'Invoice follow-up auto-sent (3rd reminder)', client: 'Vora Logistics', status: 'unpaid' },
  ];

  const documents = [
    ['HDFC_Aug2025.pdf', 'Sharma Textiles', 'Bank statement', 'Aug 25', 'WhatsApp', 98, 'validated', '11:08 AM'],
    ['Sales_Register_Aug.xlsx', 'Patel Pharma', 'Sales register', 'Aug 25', 'Email', 94, 'validated', '10:44 AM'],
    ['GSTR1_Challan.pdf', 'Patel Pharma', 'GST challan', 'Aug 25', 'WhatsApp', 99, 'validated', '10:12 AM'],
    ['Purchase_Inv_Batch2.zip', 'Modi Constr.', 'Purchase invoices', 'Aug 25', 'WhatsApp', 76, 'pending-review', '9:51 AM'],
    ['bank_stmt_july.jpg', 'Rajkot Traders', 'Bank statement', 'Jul 25', 'WhatsApp', 62, 'flagged', '9:14 AM'],
    ['PAN_copy.pdf', 'Shree Balaji', 'PAN card', '—', 'Client portal', 100, 'validated', 'Yesterday'],
    ['Form16_FY24-25.pdf', 'Mehta Jewellers', 'Form 16', 'FY24-25', 'Email', 97, 'validated', 'Yesterday'],
  ];

  const invoices = [
    ['KYZ-0451', 'Shree Balaji Industries', '01 Sep', '15 Sep', '₹28,000', 'link sent · opened 4×', 'overdue', 12],
    ['KYZ-0450', 'Modi Construction', '01 Sep', '15 Sep', '₹22,000', 'link sent · opened 2×', 'overdue', 2],
    ['KYZ-0449', 'Sharma Textiles', '01 Sep', '15 Sep', '₹12,000', 'paid', 'paid', 0],
    ['KYZ-0448', 'Patel Pharmaceuticals', '01 Sep', '15 Sep', '₹12,000', 'paid · UPI', 'paid', 0],
    ['KYZ-0447', 'Mehta Jewellers', '01 Sep', '15 Sep', '₹18,000', 'paid · NetBanking', 'paid', 0],
    ['KYZ-0446', 'Rajkot Traders', '01 Sep', '15 Sep', '₹8,000', 'link sent', 'sent', 0],
    ['KYZ-0445', 'Vora Logistics', '16 Aug', '31 Aug', '₹14,000', 'follow-up T+14 sent', 'overdue', 17],
  ];

  const automationRules = [
    { name: 'GSTR reminder cascade', trig: 'Every 20th (GSTR-3B)', scope: '124 clients', runs: 2840, success: 98.2, on: true, type: 'compliance' },
    { name: 'Document auto-collection', trig: 'T-5 before any deadline', scope: '148 clients', runs: 1602, success: 96.4, on: true, type: 'docs' },
    { name: 'AI query responder', trig: 'On inbound WhatsApp msg', scope: 'All clients', runs: 418, success: 94.0, on: true, type: 'ai' },
    { name: 'Filed → ARN confirmation', trig: 'Manual "Filed" marker', scope: 'All compliances', runs: 1214, success: 100, on: true, type: 'compliance' },
    { name: 'Invoice follow-up (T+7, T+14, T+30)', trig: 'Invoice unpaid', scope: 'Billing module', runs: 112, success: 88.4, on: true, type: 'billing' },
    { name: 'Birthday / anniversary wishes', trig: 'On client birthday', scope: '148 clients', runs: 9, success: 100, on: false, type: 'engage' },
    { name: 'Bank statement → GST coding', trig: 'On statement upload', scope: 'Professional plan', runs: 2417, success: 91.2, on: true, type: 'ai' },
  ];

  // Map a real client object from API to a UI-friendly shape with avatar slot.
  // services from API are list[str] like ["GST", "TDS"] — pass through.
  function decorateClient(c, index = 0) {
    const palette = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7'];
    const avatar = palette[index % palette.length];
    return {
      id: c.id,
      name: c.name,
      type: ({
        individual: 'Individual', proprietorship: 'Proprietorship',
        partnership: 'Partnership', llp: 'LLP', private_limited: 'Private Limited',
        public_limited: 'Public Limited', huf: 'HUF', trust: 'Trust', society: 'Society',
      })[c.client_type] || c.client_type,
      gstin: c.gstin || '—',
      pan: c.pan || '—',
      phone: c.phone,
      email: c.email,
      contact: c.name.split(' ')[0],
      services: c.services || [],
      status: 'active',
      onboarded: c.created_at ? new Date(c.created_at).toISOString().slice(0, 10) : '',
      docs: 0, pending: 0, turnover: '—',
      avatar,
      address: c.address, city: c.city, state: c.state,
      _raw: c,
    };
  }

  return { conversations, messages, activity, documents, invoices, automationRules, decorateClient };
})();
