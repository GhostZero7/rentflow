# Mobile Money Integration - Technical Design

## Core Principle: RentFlow NEVER Touches Money

**Critical**: RentFlow is a tracking and notification system, NOT a payment processor. Money flows directly from tenant to landlord, always.

---

## How It Works

### Option 1: SMS Notification Monitoring (Recommended - Simple & Trustworthy)

#### The Flow
1. **Tenant pays landlord directly** via MTN MoMo/Airtel Money (as they do now)
2. **Landlord receives SMS** from mobile money provider: "You have received K2,500 from +260977123456"
3. **Landlord forwards SMS to RentFlow** (via WhatsApp or dedicated number)
4. **RentFlow parses the SMS** and extracts:
   - Amount received
   - Sender phone number
   - Date/time
   - Transaction ID
5. **RentFlow matches payment** to tenant by phone number
6. **Auto-records payment** in the system
7. **Sends confirmation** to both landlord and tenant

#### Why This Works
✅ Money goes directly to landlord's mobile money account
✅ Landlord maintains full control
✅ No trust issues - RentFlow never sees the money
✅ Works with existing mobile money accounts
✅ No API integration needed (Phase 1)
✅ Simple to implement

#### Implementation
```python
# SMS Parser Service
class MobileMoneyParser:
    def parse_mtn_sms(self, sms_text):
        # "You have received K2,500.00 from +260977123456. 
        #  Transaction ID: MP123456789"
        
        patterns = {
            'amount': r'K([\d,]+\.?\d*)',
            'phone': r'\+260\d{9}',
            'transaction_id': r'MP\d+'
        }
        
        # Extract data
        # Match to tenant by phone
        # Auto-record payment
        # Send confirmations
```

#### User Experience
**Landlord**: 
1. Receives MoMo notification: "K2,500 from +260977123456"
2. Forwards to RentFlow WhatsApp: +260 XXX XXX XXX
3. Gets instant reply: "✅ Payment recorded for John Mwansa - Unit 101"

**Tenant**:
- Pays landlord directly (as usual)
- Gets WhatsApp receipt from RentFlow automatically

---

### Option 2: Mobile Money API Integration (Advanced - Requires Merchant Account)

#### The Flow
1. **Landlord connects their mobile money merchant account** to RentFlow
2. **RentFlow monitors transactions** via API webhooks
3. **When payment received**, RentFlow gets notification from MTN/Airtel
4. **Auto-records payment** and sends confirmations

#### Why This is More Complex
❌ Requires landlord to have merchant account (not all do)
❌ API access requires business registration
❌ More setup complexity
❌ Still doesn't solve trust issue (landlord might think we can access funds)
✅ More automated (no SMS forwarding)
✅ Real-time notifications

#### When to Use
- For property management companies
- Landlords with 10+ properties
- Enterprise tier customers

---

### Option 3: Payment Links (Hybrid Approach)

#### The Flow
1. **RentFlow generates unique payment link** for each rent schedule
2. **Link sent to tenant** via WhatsApp: "Pay your rent: rentflow.app/pay/abc123"
3. **Tenant clicks link** → Redirected to payment gateway (Flutterwave/Paystack)
4. **Tenant enters their mobile money number**
5. **Payment gateway prompts** mobile money payment
6. **Money goes directly to landlord's account** (via payment gateway)
7. **Payment gateway notifies RentFlow** via webhook
8. **RentFlow auto-records** payment

#### Money Flow
```
Tenant → Payment Gateway → Landlord's Bank/MoMo
                ↓
         (notification only)
                ↓
            RentFlow
```

#### Why This Works
✅ Professional payment experience
✅ Money never touches RentFlow
✅ Automatic recording
✅ Works for all payment methods (MoMo, card, bank)
✅ Payment gateway handles trust/security
❌ Transaction fees (1-3%)
❌ Requires payment gateway account

---

## Recommended Implementation Strategy

### Phase 1: SMS Forwarding (Month 1-2)
**Goal**: Prove the concept with zero risk

**Features**:
- Landlord forwards MoMo SMS to RentFlow WhatsApp
- RentFlow parses and auto-records
- Sends confirmation to both parties
- Manual fallback if parsing fails

**Benefits**:
- Zero setup for landlord
- Works with existing accounts
- No trust issues
- Quick to implement

**Limitations**:
- Requires manual forwarding
- Only works if landlord remembers to forward

---

### Phase 2: WhatsApp Business API (Month 3-4)
**Goal**: Make SMS forwarding seamless

**Features**:
- Dedicated WhatsApp number for RentFlow
- Landlord forwards MoMo SMS to this number
- Instant parsing and confirmation
- Chat history for audit trail

**Benefits**:
- More professional
- Better tracking
- Two-way communication

---

### Phase 3: Payment Links (Month 5-6)
**Goal**: Eliminate manual forwarding

**Features**:
- Generate payment links per rent schedule
- Tenant pays via link
- Automatic recording
- Works for all payment methods

**Benefits**:
- Fully automated
- Professional experience
- No SMS forwarding needed

**Trade-offs**:
- Transaction fees
- Requires payment gateway setup

---

## Trust & Security Considerations

### How to Build Trust

1. **Clear Communication**
   - Landing page: "Money goes directly to your mobile money account"
   - FAQ: "Does RentFlow handle my money? No, never."
   - Onboarding: Explain the SMS forwarding process

2. **Transparency**
   - Show transaction IDs from mobile money provider
   - Link to original SMS in payment record
   - Audit trail of all actions

3. **Landlord Control**
   - Landlord can always manually record payments
   - SMS forwarding is optional
   - Can disable auto-recording anytime

4. **Social Proof**
   - Testimonials from early users
   - "Used by 100+ landlords in Lusaka"
   - Case studies showing time saved

---

## Technical Implementation

### SMS Parsing Service

```python
# apps/payments/sms_parser.py

class MobileMoneyParser:
    """Parse mobile money SMS notifications"""
    
    MTN_PATTERN = r'You have received K([\d,]+\.?\d*) from (\+260\d{9})'
    AIRTEL_PATTERN = r'You received K([\d,]+\.?\d*) from (\+260\d{9})'
    
    def parse(self, sms_text: str, landlord: Landlord):
        """Parse SMS and auto-record payment"""
        
        # Try MTN pattern
        match = re.search(self.MTN_PATTERN, sms_text)
        if not match:
            # Try Airtel pattern
            match = re.search(self.AIRTEL_PATTERN, sms_text)
        
        if not match:
            return {'error': 'Could not parse SMS'}
        
        amount = Decimal(match.group(1).replace(',', ''))
        phone = match.group(2)
        
        # Find tenant by phone number
        tenant = Tenant.objects.filter(
            landlord=landlord,
            phone_number=phone
        ).first()
        
        if not tenant:
            return {
                'error': 'Tenant not found',
                'phone': phone,
                'amount': amount
            }
        
        # Find pending rent schedule
        schedule = RentSchedule.objects.filter(
            lease__tenant=tenant,
            status__in=['PENDING', 'LATE', 'PARTIALLY_PAID']
        ).order_by('due_date').first()
        
        if not schedule:
            return {
                'error': 'No pending rent found',
                'tenant': tenant.full_name,
                'amount': amount
            }
        
        # Record payment
        payment = Payment.objects.create(
            rent_schedule=schedule,
            amount=amount,
            payment_date=timezone.now().date(),
            payment_method=Payment.Method.MTN_MOMO,
            transaction_reference=self._extract_transaction_id(sms_text),
            notes=f'Auto-recorded from SMS: {sms_text[:50]}',
            recorded_by=landlord.user
        )
        
        schedule.mark_paid(amount)
        
        return {
            'success': True,
            'payment': payment,
            'tenant': tenant,
            'schedule': schedule
        }
```

### WhatsApp Integration

```python
# apps/notifications/whatsapp_handler.py

class WhatsAppHandler:
    """Handle incoming WhatsApp messages"""
    
    def handle_incoming_message(self, from_number: str, message: str):
        """Process incoming WhatsApp message"""
        
        # Find landlord by phone number
        landlord = Landlord.objects.filter(
            phone_number=from_number
        ).first()
        
        if not landlord:
            return "Please register at rentflow.app first"
        
        # Check if message looks like MoMo SMS
        if 'received' in message.lower() and 'K' in message:
            parser = MobileMoneyParser()
            result = parser.parse(message, landlord)
            
            if result.get('success'):
                return (
                    f"✅ Payment recorded!\n\n"
                    f"Tenant: {result['tenant'].full_name}\n"
                    f"Amount: K{result['payment'].amount}\n"
                    f"Unit: {result['schedule'].lease.unit.unit_number}\n"
                    f"Balance: K{result['schedule'].outstanding_balance()}"
                )
            else:
                return (
                    f"❌ Could not auto-record payment\n\n"
                    f"Reason: {result.get('error')}\n"
                    f"Please record manually at rentflow.app"
                )
        
        return "Forward your MoMo SMS to auto-record payments"
```

---

## User Onboarding Flow

### Step 1: Setup
1. Landlord creates account
2. Adds properties and tenants
3. Sees prompt: "Want to auto-record payments?"

### Step 2: Education
```
How it works:
1. Tenant pays you directly via MoMo (as usual)
2. You receive SMS: "You received K2,500 from +260977123456"
3. Forward that SMS to our WhatsApp: +260 XXX XXX XXX
4. We auto-record the payment and send confirmation

Your money stays in YOUR account. We just track it.
```

### Step 3: First Payment
1. Landlord receives MoMo SMS
2. Forwards to RentFlow WhatsApp
3. Gets instant confirmation
4. Sees payment recorded in dashboard
5. 🎉 Success!

---

## Alternative: Manual Entry with Smart Suggestions

If SMS forwarding feels too complex, we can make manual entry smarter:

### Smart Payment Recording
1. Landlord clicks "Record Payment"
2. System shows: "Recent MoMo transactions from your phone?"
3. Landlord pastes SMS or enters amount
4. System suggests matching tenant by amount/date
5. One-click to confirm

This is less automated but still reduces manual work.

---

## Comparison Matrix

| Approach | Trust Level | Automation | Setup Complexity | Cost |
|----------|-------------|------------|------------------|------|
| SMS Forwarding | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Free |
| API Integration | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | Free |
| Payment Links | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 1-3% fee |
| Manual + Smart | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ | Free |

---

## Recommendation

**Start with SMS Forwarding** because:
1. ✅ Highest trust (money never touches RentFlow)
2. ✅ Zero setup for landlord
3. ✅ Works with existing accounts
4. ✅ Quick to implement
5. ✅ Easy to explain
6. ✅ No transaction fees

**Later add Payment Links** for:
- Landlords who want fully automated flow
- Tenants who prefer online payment
- Professional property managers

---

## Marketing Message

### Landing Page Copy
```
"Stop manually tracking payments.
Forward your MoMo SMS, we'll do the rest.

Your money stays in YOUR account.
We just help you track it."
```

### Trust Badges
- 🔒 We never handle your money
- 📱 Works with your existing MoMo account
- ✅ Money goes directly to you
- 🚫 No transaction fees

---

## Conclusion

The SMS forwarding approach is the sweet spot:
- **Trustworthy**: Money never touches RentFlow
- **Simple**: Works with existing accounts
- **Automated**: Reduces manual entry by 80%
- **Free**: No transaction fees
- **Quick**: Can implement in 2-3 weeks

This solves the automation problem without creating trust issues. Landlords maintain full control of their money while getting the convenience of automatic tracking.
