from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Money, Movement


class SignupViewTests(TestCase):
    def test_valid_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "new-finance-user",
                "password1": "R7!qLm2#vX9p",
                "password2": "R7!qLm2#vX9p",
            },
        )

        self.assertRedirects(response, reverse("opening_balance"))
        self.assertTrue(
            get_user_model().objects.filter(username="new-finance-user").exists()
        )

    def test_short_password_is_rejected(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "short-password-user",
                "password1": "Ab1!",
                "password2": "Ab1!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(username="short-password-user").exists()
        )
        self.assertContains(response, "This password is too short")

    def test_numeric_password_is_rejected(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "numeric-password-user",
                "password1": "12345678",
                "password2": "12345678",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(username="numeric-password-user").exists()
        )
        self.assertContains(response, "entirely numeric")

    def test_mismatched_passwords_are_rejected(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "mismatch-user",
                "password1": "R7!qLm2#vX9p",
                "password2": "Different7!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(username="mismatch-user").exists()
        )
        self.assertContains(response, "The two password fields didn")


class OpeningBalanceViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="finance-user",
            password="test-password",
        )
        self.client.force_login(self.user)
        self.url = reverse("opening_balance")

    def test_valid_form_saves_balance_for_logged_in_user(self):
        response = self.client.post(self.url, {"amount": "125.50"})

        self.assertRedirects(response, reverse("finance"))
        money = Money.objects.get(owner=self.user)
        self.assertEqual(money.amount, Decimal("125.50"))

    def test_invalid_form_is_rendered_again(self):
        response = self.client.post(self.url, {"amount": "-5.00"})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "opening_form.html")
        self.assertFalse(Money.objects.filter(owner=self.user).exists())


class MovementBalanceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="movement-user",
            password="test-password",
        )
        self.client.force_login(self.user)
        self.money = Money.objects.create(
            owner=self.user,
            amount=Decimal("100.00"),
        )

    def test_dashboard_adds_income_and_subtracts_expenses(self):
        income = Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.INCOME,
            amount=Decimal("50.00"),
            description="Salario",
        )
        Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("12.35"),
            description="Supermercado",
        )

        response = self.client.get(reverse("finance"))

        self.assertEqual(response.context["current_balance"], Decimal("137.65"))
        self.assertContains(response, "Current balance")
        self.assertContains(response, "137.65")
        self.assertContains(response, "Income")
        self.assertContains(response, "Salario")
        self.assertContains(response, "Expense")
        self.assertContains(response, "Supermercado")
        self.assertContains(
            response,
            f'href="{reverse("movement_detail", args=[income.pk])}"',
        )

    def test_new_movement_is_saved_to_logged_in_users_money(self):
        response = self.client.post(
            reverse("add_movement"),
            {
                "movement_type": Movement.Type.EXPENSE,
                "amount": "10.00",
                "description": "Tienda",
            },
        )

        self.assertRedirects(response, reverse("finance"))
        movement = Movement.objects.get(description="Tienda")
        self.assertEqual(movement.money, self.money)

    def test_new_movement_saves_selected_date(self):
        selected_date = date(2026, 11, 12)

        response = self.client.post(
            reverse("add_movement"),
            {
                "movement_type": Movement.Type.EXPENSE,
                "amount": "10.00",
                "description": "Compra de ayer",
                "date": selected_date.isoformat(),
            },
        )

        self.assertRedirects(response, reverse("finance"))
        movement = Movement.objects.get(description="Compra de ayer")
        self.assertEqual(movement.date, selected_date)

    def test_add_movement_form_renders_date_input(self):
        response = self.client.get(reverse("add_movement"))

        self.assertContains(response, 'type="date"')
        self.assertContains(response, 'name="date"')

    def test_update_movement_form_prefills_existing_values(self):
        movement = Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("25.00"),
            description="Groceries",
            date=date(2026, 3, 4),
        )

        response = self.client.get(
            reverse("update_movement", args=[movement.pk])
        )

        self.assertContains(response, 'name="amount" value="25.00"')
        self.assertContains(response, 'name="description" value="Groceries"')
        self.assertContains(response, 'name="date" value="2026-03-04"')

    def test_user_cannot_view_or_edit_another_users_movement(self):
        other_user = get_user_model().objects.create_user(
            username="other-movement-user",
            password="test-password",
        )
        other_money = Money.objects.create(
            owner=other_user,
            amount=Decimal("100.00"),
        )
        movement = Movement.objects.create(
            money=other_money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("25.00"),
            description="Private groceries",
        )

        detail_response = self.client.get(
            reverse("movement_detail", args=[movement.pk])
        )
        update_response = self.client.post(
            reverse("update_movement", args=[movement.pk]),
            {
                "movement_type": Movement.Type.INCOME,
                "amount": "500.00",
                "description": "Changed by another user",
                "date": "2026-11-13",
            },
        )

        self.assertEqual(detail_response.status_code, 404)
        self.assertEqual(update_response.status_code, 404)
        movement.refresh_from_db()
        self.assertEqual(movement.description, "Private groceries")
        self.assertEqual(movement.amount, Decimal("25.00"))

    def test_movement_detail_requires_confirmation_before_deleting(self):
        movement = Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("25.00"),
            description="Groceries",
        )

        response = self.client.get(
            reverse("movement_detail", args=[movement.pk])
        )

        self.assertContains(response, 'method="post"')
        self.assertContains(
            response,
            "return confirm('Are you sure you want to delete this movement?');",
        )

    def test_delete_movement_requires_post(self):
        movement = Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("25.00"),
            description="Groceries",
        )

        response = self.client.get(
            reverse("delete_movement", args=[movement.pk])
        )

        self.assertEqual(response.status_code, 405)
        self.assertTrue(Movement.objects.filter(pk=movement.pk).exists())

    def test_delete_movement_post_deletes_and_redirects(self):
        movement = Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("25.00"),
            description="Groceries",
        )

        response = self.client.post(
            reverse("delete_movement", args=[movement.pk])
        )

        self.assertRedirects(response, reverse("movement_list"))
        self.assertFalse(Movement.objects.filter(pk=movement.pk).exists())

    def test_movement_list_shows_sign_based_on_movement_type(self):
        income = Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.INCOME,
            amount=Decimal("50.00"),
            description="Salary",
        )
        Movement.objects.create(
            money=self.money,
            movement_type=Movement.Type.EXPENSE,
            amount=Decimal("12.35"),
            description="Groceries",
        )

        response = self.client.get(reverse("movement_list"))

        self.assertContains(response, "+50.00")
        self.assertContains(response, "-12.35")
        self.assertContains(
            response,
            f'href="{reverse("movement_detail", args=[income.pk])}"',
        )
