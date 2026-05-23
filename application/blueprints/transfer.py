from flask import Blueprint, Response, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from ..models.models import Account, Transfer, db
from ..forms.TransferForms import TransferForm, TransferHistoryForm
import csv
from io import StringIO

transfer = Blueprint('transfer', __name__)
@transfer.route('/transfer_history', methods=['GET', 'POST'])
@login_required
def transferhistory():
    print("TRANSFER HISTORY ROUTE STARTED")

    form = TransferHistoryForm()

    accounts = Account.query.filter_by(user_id=current_user.id).all()

    form.from_account_id.choices = [
        (str(account.id), f'{account.name} ({account.balance} PLN)')
        for account in accounts
    ]

    incomes = []
    outcomes = []

    if form.validate_on_submit():
        print("FORM OK")
        account_id = form.from_account_id.data

        account = Account.query.filter_by(id=account_id).first_or_404()

        if account.user_id != current_user.id:
            abort(403)

        # incomes = Transfer.query.filter_by(
        #   to_account_id=account_id,
        #  status='completed'
        # ).all()

        outcomes = Transfer.query.filter_by(
            from_account_id=account_id,
            status='completed'
        ).all()
        print("Incomes:", incomes)
        print("Outcomes:", outcomes)
    else:
        print("FORM ERRORS:", form.errors)

    return render_template(
        'transfer_history.html',
        form=form,
        incomes=incomes,
        outcomes=outcomes
    )

@transfer.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfercash():
    form = TransferForm()

    accounts = Account.query.filter_by(user_id=current_user.id).all()
    form.from_account_id.choices = [
        (str(account.id), f'{account.name} ({account.balance} PLN)')
        for account in accounts
    ]

    if form.validate_on_submit():
        flash('Transfer function works.', 'success')
        return redirect(url_for('account.show_user_accounts'))

    return render_template('transfer.html', form=form)

@transfer.route('/export_transfer_history')
@login_required
def export_transfer_history():
    accounts = Account.query.filter_by(user_id=current_user.id).all()
    account_ids = [account.id for account in accounts]

    transfers = Transfer.query.filter(
        (Transfer.from_account_id.in_(account_ids)) |
        (Transfer.to_account_id.in_(account_ids))
    ).all()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(['UUID', 'From Account', 'To Account', 'Title', 'Amount', 'Status', 'Date'])

    for transfer_item in transfers:
        writer.writerow([
            transfer_item.uuid,
            transfer_item.from_account_id,
            transfer_item.to_account_id,
            transfer_item.title,
            transfer_item.amount,
            transfer_item.status,
            transfer_item.timestamp
        ])

    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=transfer_history.csv'

    return response