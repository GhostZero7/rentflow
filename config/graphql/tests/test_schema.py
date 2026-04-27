from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from apps.payments.models import RentSchedule
from apps.properties.models import Property, Unit
from apps.tenants.models import Lease, Tenant
from apps.users.models import Landlord
from config.graphql.schema import schema

User = get_user_model()


class TestGraphQLSchema(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_me_query_returns_authenticated_landlord(self):
        user = User.objects.create_user(
            username='graphql-user',
            password='supersecret123',
            first_name='Graph',
            last_name='User',
        )
        landlord = Landlord.objects.create(
            user=user,
            phone_number='+260977123456',
            business_name='RentFlow HQ',
        )
        request = self.factory.post('/graphql/')
        request.user = user

        result = schema.execute(
            '''
            query {
              me {
                id
                fullName
                businessName
              }
            }
            ''',
            context_value=request,
        )

        self.assertIsNone(result.errors)
        self.assertEqual(result.data['me']['id'], str(landlord.id))
        self.assertEqual(result.data['me']['businessName'], 'RentFlow HQ')

    def test_register_landlord_mutation_creates_landlord(self):
        request = self.factory.post('/graphql/')
        request.user = SimpleNamespace(is_authenticated=False)

        result = schema.execute(
            '''
            mutation {
              registerLandlord(
                input: {
                  username: "new-landlord"
                  email: "new@example.com"
                  password: "supersecret123"
                  firstName: "New"
                  lastName: "Landlord"
                  phoneNumber: "+260966000000"
                  businessName: "New Rentals"
                }
              ) {
                landlord {
                  user {
                    username
                  }
                  businessName
                }
              }
            }
            ''',
            context_value=request,
        )

        self.assertIsNone(result.errors)
        self.assertTrue(User.objects.filter(username='new-landlord').exists())
        self.assertTrue(Landlord.objects.filter(user__username='new-landlord').exists())

    def test_record_mobile_money_sms_mutation_records_payment(self):
        user = User.objects.create_user(
            username='graphql-momo',
            password='supersecret123',
        )
        landlord = Landlord.objects.create(
            user=user,
            phone_number='+260977123456',
            business_name='GraphQL Rentals',
        )
        property_obj = Property.objects.create(
            landlord=landlord,
            name='Sunset Apartments',
            address='Plot 123',
            city='Lusaka',
            country='Zambia',
        )
        unit = Unit.objects.create(
            property=property_obj,
            unit_number='A1',
            unit_type=Unit.UnitType.FLAT,
            status=Unit.Status.OCCUPIED,
            base_rent_amount='2500.00',
        )
        tenant = Tenant.objects.create(
            landlord=landlord,
            full_name='John Mwansa',
            phone_number='0977123456',
            is_active=True,
        )
        lease = Lease.objects.create(
            unit=unit,
            tenant=tenant,
            rent_amount='2500.00',
            start_date='2026-04-01',
            end_date='2027-03-31',
            status=Lease.Status.ACTIVE,
            payment_day=5,
            deposit_amount='0.00',
        )
        schedule = RentSchedule.objects.create(
            lease=lease,
            due_date='2026-04-05',
            amount_due='2500.00',
            amount_paid='0.00',
            status=RentSchedule.Status.PENDING,
            period_month=4,
            period_year=2026,
        )

        request = self.factory.post('/graphql/')
        request.user = user

        result = schema.execute(
            '''
            mutation {
              recordMobileMoneySms(
                input: {
                  smsText: "You have received K2,500.00 from +260977123456. Transaction ID: MP123456789"
                }
              ) {
                result {
                  message
                  parsed {
                    provider
                    senderPhone
                    transactionReference
                  }
                  tenant {
                    fullName
                  }
                  payment {
                    amount
                    paymentMethod
                    transactionReference
                  }
                  rentSchedule {
                    id
                    status
                  }
                }
              }
            }
            ''',
            context_value=request,
        )

        schedule.refresh_from_db()

        self.assertIsNone(result.errors)
        self.assertEqual(result.data['recordMobileMoneySms']['result']['tenant']['fullName'], 'John Mwansa')
        self.assertEqual(result.data['recordMobileMoneySms']['result']['parsed']['provider'], 'MTN MoMo')
        self.assertEqual(result.data['recordMobileMoneySms']['result']['payment']['transactionReference'], 'MP123456789')
        self.assertEqual(schedule.status, RentSchedule.Status.PAID)
