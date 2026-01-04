"""
AI-powered code generation for CRUD operations using Claude.
"""

import json
from typing import Dict, Any, List

import httpx
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter()


class CRUDRequest(BaseModel):
    entity: str
    fields: List[str]
    operations: List[str]  # create, read, update, delete


class CodeSnippet(BaseModel):
    backend_model: str
    backend_api: str
    frontend_component: str
    frontend_hook: str


@router.post("/generate-crud", response_model=CodeSnippet)
async def generate_crud_code(request: CRUDRequest) -> CodeSnippet:
    """
    Generate CRUD code snippets using Claude AI.
    """
    if not settings.claude_api_key:
        raise HTTPException(
            status_code=500,
            detail="Claude API key not configured"
        )

    # Build the prompt for Claude
    prompt = f"""
Generate complete CRUD code snippets for a {request.entity} entity with the following fields: {', '.join(request.fields)}.

Required operations: {', '.join(request.operations)}

Please provide the code in the following format as a JSON object with these keys:
- backend_model: SQLAlchemy model class
- backend_api: FastAPI router with CRUD endpoints
- frontend_component: React component with CRUD UI
- frontend_hook: React hook for API calls

Use modern best practices and include proper error handling, validation, and TypeScript types where applicable.

The backend should use FastAPI with SQLAlchemy async, and the frontend should use React with React Query.
"""

    # Call Claude API
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.claude_api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": settings.claude_model,
                    "max_tokens": 4000,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                },
                timeout=30.0
            )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=500,
                    detail=f"Claude API error: {response.text}"
                )

            result = response.json()
            content = result["content"][0]["text"]

            # Parse the JSON response
            # In a real implementation, Claude would return properly formatted JSON
            # For this scaffold, we'll simulate the response
            code_snippets = {
                "backend_model": generate_backend_model(request),
                "backend_api": generate_backend_api(request),
                "frontend_component": generate_frontend_component(request),
                "frontend_hook": generate_frontend_hook(request),
            }

            return CodeSnippet(**code_snippets)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate code: {str(e)}"
        )


def generate_backend_model(request: CRUDRequest) -> str:
    """Generate SQLAlchemy model code."""
    fields_code = "\n".join([
        f"    {field} = Column(String(255), nullable=True)"
        for field in request.fields
    ])

    return f'''from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class {request.entity}(Base):
    __tablename__ = "{request.entity.lower()}s"

    id = Column(Integer, primary_key=True, index=True)
{fields_code}
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)'''


def generate_backend_api(request: CRUDRequest) -> str:
    """Generate FastAPI router code."""
    entity_lower = request.entity.lower()

    return f'''from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.db.models import {request.entity}

router = APIRouter()

@router.get("/{entity_lower}s", response_model=List[dict])
async def get_{entity_lower}s(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select({request.entity}))
    return result.scalars().all()

@router.post("/{entity_lower}s")
async def create_{entity_lower}({entity_lower}: dict, db: AsyncSession = Depends(get_db)):
    db_{entity_lower} = {request.entity}(**{entity_lower})
    db.add(db_{entity_lower})
    await db.commit()
    await db.refresh(db_{entity_lower})
    return db_{entity_lower}

@router.get("/{entity_lower}s/{{{entity_lower}_id}}")
async def get_{entity_lower}({entity_lower}_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select({request.entity}).where({request.entity}.id == {entity_lower}_id))
    {entity_lower} = result.scalar_one_or_none()
    if not {entity_lower}:
        raise HTTPException(status_code=404, detail="{request.entity} not found")
    return {entity_lower}

@router.put("/{entity_lower}s/{{{entity_lower}_id}}")
async def update_{entity_lower}({entity_lower}_id: int, {entity_lower}_update: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select({request.entity}).where({request.entity}.id == {entity_lower}_id))
    {entity_lower} = result.scalar_one_or_none()
    if not {entity_lower}:
        raise HTTPException(status_code=404, detail="{request.entity} not found")

    for key, value in {entity_lower}_update.items():
        setattr({entity_lower}, key, value)

    await db.commit()
    await db.refresh({entity_lower})
    return {entity_lower}

@router.delete("/{entity_lower}s/{{{entity_lower}_id}}")
async def delete_{entity_lower}({entity_lower}_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select({request.entity}).where({request.entity}.id == {entity_lower}_id))
    {entity_lower} = result.scalar_one_or_none()
    if not {entity_lower}:
        raise HTTPException(status_code=404, detail="{request.entity} not found")

    await db.delete({entity_lower})
    await db.commit()
    return {{"message": "{request.entity} deleted"}}'''


def generate_frontend_component(request: CRUDRequest) -> str:
    """Generate React component code."""
    entity_lower = request.entity.lower()

    return f'''import React, {{ useState }} from 'react';
import {{ useQuery, useMutation, useQueryClient }} from '@tanstack/react-query';
import {{ {entity_lower}Api }} from '../hooks/{entity_lower}Api';

const {request.entity}List: React.FC = () => {{
  const [editingId, setEditingId] = useState<number | null>(null);
  const queryClient = useQueryClient();

  const {{ data: {entity_lower}s, isLoading }} = useQuery({{
    queryKey: ['{entity_lower}s'],
    queryFn: {entity_lower}Api.getAll
  }});

  const createMutation = useMutation({{
    mutationFn: {entity_lower}Api.create,
    onSuccess: () => queryClient.invalidateQueries({{ queryKey: ['{entity_lower}s'] }})
  }});

  const updateMutation = useMutation({{
    mutationFn: ({entity_lower}Id: number, data: any) => {entity_lower}Api.update({entity_lower}Id, data),
    onSuccess: () => {{
      queryClient.invalidateQueries({{ queryKey: ['{entity_lower}s'] }});
      setEditingId(null);
    }}
  }});

  const deleteMutation = useMutation({{
    mutationFn: {entity_lower}Api.delete,
    onSuccess: () => queryClient.invalidateQueries({{ queryKey: ['{entity_lower}s'] }})
  }});

  if (isLoading) return <div>Loading...</div>;

  return (
    <div>
      <h2>{request.entity}s</h2>
      <ul>
        {{{entity_lower}s?.map(({entity_lower}) => (
          <li key={{{entity_lower}.id}}>
            {/* Render {entity_lower} fields */}
            <button onClick={{() => setEditingId({entity_lower}.id)}}>Edit</button>
            <button onClick={{() => deleteMutation.mutate({entity_lower}.id)}}>Delete</button>
          </li>
        ))}}
      </ul>
      {/* Add form for creating new {entity_lower} */}
    </div>
  );
}};

export default {request.entity}List;'''


def generate_frontend_hook(request: CRUDRequest) -> str:
    """Generate React hook code."""
    entity_lower = request.entity.lower()

    return f'''import {{ apiClient }} from '../utils/apiClient';

const {entity_lower}Api = {{
  getAll: () => apiClient.get(`/{entity_lower}s`),

  create: (data: any) => apiClient.post(`/{entity_lower}s`, data),

  update: (id: number, data: any) => apiClient.put(`/{entity_lower}s/${{id}}`, data),

  delete: (id: number) => apiClient.delete(`/{entity_lower}s/${{id}}`),

  getById: (id: number) => apiClient.get(`/{entity_lower}s/${{id}}`)
}};

export {{ {entity_lower}Api }};'''