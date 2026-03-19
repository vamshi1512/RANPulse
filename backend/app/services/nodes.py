from __future__ import annotations

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.action import ControlAction
from app.models.incident import Incident
from app.models.node import Node
from app.schemas.nodes import (
    MetricSnapshotRead,
    NodeActionRead,
    NodeDetailRead,
    NodeIncidentSummaryRead,
    NodeRead,
)
from app.services.telemetry import TelemetryService


class NodeService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.telemetry = TelemetryService(session)

    async def list_nodes(
        self,
        *,
        q: str | None = None,
        region: str | None = None,
        status: str | None = None,
    ) -> list[NodeRead]:
        statement = select(Node).order_by(Node.region, Node.name)
        if q:
            like = f"%{q.lower()}%"
            statement = statement.where(or_(Node.name.ilike(like), Node.site_code.ilike(like), Node.region.ilike(like)))
        if region:
            statement = statement.where(Node.region == region)
        if status:
            statement = statement.where(Node.status == status)

        nodes = list((await self.session.execute(statement)).scalars().all())
        latest = await self.telemetry.latest_by_node()
        incident_counts = {
            node_id: count
            for node_id, count in (
                await self.session.execute(
                    select(Incident.node_id, func.count(Incident.id))
                    .where(Incident.status.in_(["open", "acknowledged"]))
                    .group_by(Incident.node_id)
                )
            ).all()
        }
        return [self._serialize_node(node, latest.get(node.id), incident_counts.get(node.id, 0)) for node in nodes]

    async def get_node(self, node_id: str) -> NodeDetailRead:
        node = await self.session.get(Node, node_id)
        if not node:
            raise ValueError("Node not found")
        latest = (await self.telemetry.latest_by_node()).get(node_id)
        open_incidents = (
            await self.session.execute(
                select(func.count(Incident.id)).where(
                    Incident.node_id == node_id,
                    Incident.status.in_(["open", "acknowledged"]),
                )
            )
        ).scalar_one()
        history = await self.telemetry.history_for_node(node_id)
        actions = list(
            (
                await self.session.execute(
                    select(ControlAction).where(ControlAction.node_id == node_id).order_by(desc(ControlAction.created_at)).limit(8)
                )
            )
            .scalars()
            .all()
        )
        incidents = list(
            (
                await self.session.execute(
                    select(Incident).where(Incident.node_id == node_id).order_by(desc(Incident.last_seen_at)).limit(8)
                )
            )
            .scalars()
            .all()
        )

        base = self._serialize_node(node, latest, open_incidents)
        return NodeDetailRead(
            **base.model_dump(),
            recent_actions=[
                NodeActionRead(
                    id=action.id,
                    action_type=action.action_type.value,
                    outcome=action.outcome.value,
                    reason=action.reason,
                    previous_capacity=action.previous_capacity,
                    new_capacity=action.new_capacity,
                    created_at=action.created_at,
                )
                for action in actions
            ],
            recent_incidents=[
                NodeIncidentSummaryRead(
                    id=incident.id,
                    title=incident.title,
                    severity=incident.severity.value,
                    status=incident.status.value,
                    last_seen_at=incident.last_seen_at,
                )
                for incident in incidents
            ],
            metric_history=[MetricSnapshotRead.model_validate(metric) for metric in history],
        )

    def _serialize_node(self, node: Node, latest_metric, open_incidents: int) -> NodeRead:
        return NodeRead(
            id=node.id,
            name=node.name,
            region=node.region,
            environment=node.environment,
            status=node.status,
            capacity=node.capacity,
            priority=node.priority,
            vendor=node.vendor,
            site_code=node.site_code,
            current_scale=node.current_scale,
            health_score=node.health_score,
            labels=node.labels,
            latest_metric=MetricSnapshotRead.model_validate(latest_metric) if latest_metric else None,
            open_incidents=open_incidents,
        )
