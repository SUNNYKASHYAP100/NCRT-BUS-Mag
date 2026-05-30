"""initial schema

Revision ID: 001
Revises:
Create Date: 2025-01-01 00:00:00
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Depot
    op.create_table('depot',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('code', sa.String(20), unique=True, nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('location_lat', sa.Float(), nullable=False),
        sa.Column('location_lng', sa.Float(), nullable=False),
        sa.Column('polygon_geojson', sa.Text(), nullable=True),
    )

    # Vehicle
    op.create_table('vehicle',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('reg_no', sa.String(20), unique=True, nullable=False),
        sa.Column('depot_id', sa.Integer(), sa.ForeignKey('depot.id'), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='active'),
    )

    # User
    op.create_table('user',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(50), unique=True, nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(200), nullable=False),
        sa.Column('role', sa.String(30), nullable=False),
        sa.Column('depot_id', sa.Integer(), sa.ForeignKey('depot.id'), nullable=True),
        sa.Column('phone', sa.String(15), nullable=True),
    )
    op.create_index('ix_user_username', 'user', ['username'])

    # Stop
    op.create_table('stop',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('lat', sa.Float(), nullable=False),
        sa.Column('lng', sa.Float(), nullable=False),
    )

    # Route
    op.create_table('route',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('code', sa.String(20), unique=True, nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('depot_id', sa.Integer(), sa.ForeignKey('depot.id'), nullable=False),
    )

    # RouteStop
    op.create_table('route_stop',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('route_id', sa.Integer(), sa.ForeignKey('route.id', ondelete='CASCADE'), nullable=False),
        sa.Column('stop_id', sa.Integer(), sa.ForeignKey('stop.id'), nullable=False),
        sa.Column('sequence', sa.Integer(), nullable=False),
        sa.Column('planned_offset_min', sa.Integer(), nullable=False, server_default='0'),
    )

    # Duty
    op.create_table('duty',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('vehicle_id', sa.Integer(), sa.ForeignKey('vehicle.id'), nullable=False),
        sa.Column('driver_id', sa.Integer(), sa.ForeignKey('user.id'), nullable=False),
        sa.Column('conductor_id', sa.Integer(), sa.ForeignKey('user.id'), nullable=True),
        sa.Column('route_id', sa.Integer(), sa.ForeignKey('route.id'), nullable=False),
        sa.Column('depot_id', sa.Integer(), sa.ForeignKey('depot.id'), nullable=False),
        sa.Column('start_time', sa.Time(), nullable=False),
        sa.Column('end_time', sa.Time(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='draft'),
        sa.Column('ack_at', sa.DateTime(), nullable=True),
    )
    op.create_index('idx_duty_date_depot', 'duty', ['date', 'depot_id'])

    # GpsPing
    op.create_table('gps_ping',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('vehicle_id', sa.Integer(), sa.ForeignKey('vehicle.id'), nullable=False),
        sa.Column('ts', sa.DateTime(), nullable=False),
        sa.Column('lat', sa.Float(), nullable=False),
        sa.Column('lng', sa.Float(), nullable=False),
        sa.Column('speed_kmh', sa.Float(), nullable=True, server_default='0'),
        sa.Column('ignition_on', sa.Boolean(), nullable=True, server_default='true'),
    )
    op.create_index('idx_gps_ping_vehicle_ts', 'gps_ping', ['vehicle_id', sa.text('ts DESC')])

    # Incident
    op.create_table('incident',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('type', sa.String(30), nullable=False),
        sa.Column('severity', sa.String(5), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='open'),
        sa.Column('raised_by', sa.Integer(), sa.ForeignKey('user.id'), nullable=False),
        sa.Column('assigned_to', sa.Integer(), sa.ForeignKey('user.id'), nullable=True),
        sa.Column('vehicle_id', sa.Integer(), sa.ForeignKey('vehicle.id'), nullable=True),
        sa.Column('depot_id', sa.Integer(), sa.ForeignKey('depot.id'), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('location_lat', sa.String(20), nullable=True),
        sa.Column('location_lng', sa.String(20), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
    )
    op.create_index('idx_incident_status_depot', 'incident', ['status', 'depot_id'])

    # IncidentEvent
    op.create_table('incident_event',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('incident_id', sa.Integer(), sa.ForeignKey('incident.id', ondelete='CASCADE'), nullable=False),
        sa.Column('ts', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('actor_id', sa.Integer(), sa.ForeignKey('user.id'), nullable=False),
        sa.Column('from_status', sa.String(20), nullable=True),
        sa.Column('to_status', sa.String(20), nullable=False),
        sa.Column('note', sa.Text(), nullable=True),
    )

    # Notice
    op.create_table('notice',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('audience_json', sa.Text(), nullable=False, server_default='{"target": "all"}'),
        sa.Column('publish_at', sa.DateTime(), nullable=True),
        sa.Column('created_by', sa.Integer(), sa.ForeignKey('user.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('require_ack', sa.Integer(), nullable=False, server_default='0'),
    )

    # NoticeRead
    op.create_table('notice_read',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('notice_id', sa.Integer(), sa.ForeignKey('notice.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('user.id'), nullable=False),
        sa.Column('read_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('notice_read')
    op.drop_table('notice')
    op.drop_table('incident_event')
    op.drop_table('incident')
    op.drop_table('gps_ping')
    op.drop_table('duty')
    op.drop_table('route_stop')
    op.drop_table('route')
    op.drop_table('stop')
    op.drop_table('user')
    op.drop_table('vehicle')
    op.drop_table('depot')
