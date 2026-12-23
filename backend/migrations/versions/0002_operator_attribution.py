"""Track who manually entered each observation."""
from alembic import op
import sqlalchemy as sa

revision = "0002_operator_attribution"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("observations", sa.Column("entered_by", sa.String(length=120), nullable=True))

def downgrade():
    op.drop_column("observations", "entered_by")
