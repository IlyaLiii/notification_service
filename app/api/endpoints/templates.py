from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import NotificationTemplate
from schemas import Template as TemplateSchema
from schemas import TemplateCreate, TemplateUpdate

router = APIRouter()


@router.post("/", response_model=TemplateSchema, status_code=status.HTTP_201_CREATED)
def create_template(template: TemplateCreate, db: Session = Depends(get_db)):
    """
    Создает новый шаблон уведомления
    """
    # Проверяем, существует ли шаблон с таким именем
    db_template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.name == template.name)
        .first()
    )
    if db_template:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Template with this name already exists",
        )

    # Создаем шаблон
    db_template = NotificationTemplate(**template.dict())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)

    return db_template


@router.get("/", response_model=List[TemplateSchema])
def get_templates(
    skip: int = 0,
    limit: int = 100,
    channel_type: str = None,
    db: Session = Depends(get_db),
):
    """
    Получает список шаблонов с возможностью фильтрации по типу канала
    """
    query = db.query(NotificationTemplate)

    if channel_type:
        query = query.filter(NotificationTemplate.channel_type == channel_type)

    templates = query.offset(skip).limit(limit).all()
    return templates


@router.get("/{template_id}", response_model=TemplateSchema)
def get_template(template_id: int, db: Session = Depends(get_db)):
    """
    Получает шаблон по ID
    """
    template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.id == template_id)
        .first()
    )
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )
    return template


@router.get("/name/{template_name}", response_model=TemplateSchema)
def get_template_by_name(template_name: str, db: Session = Depends(get_db)):
    """
    Получает шаблон по имени
    """
    template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.name == template_name)
        .first()
    )
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )
    return template


@router.put("/{template_id}", response_model=TemplateSchema)
def update_template(
    template_id: int, template_update: TemplateUpdate, db: Session = Depends(get_db)
):
    """
    Обновляет шаблон
    """
    db_template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.id == template_id)
        .first()
    )
    if not db_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )

    # Обновляем только переданные поля
    update_data = template_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_template, field, value)

    db.commit()
    db.refresh(db_template)
    return db_template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(template_id: int, db: Session = Depends(get_db)):
    """
    Удаляет шаблон
    """
    db_template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.id == template_id)
        .first()
    )
    if not db_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )

    db.delete(db_template)
    db.commit()
    return None


@router.post("/{template_id}/preview")
def preview_template(template_id: int, data: dict = {}, db: Session = Depends(get_db)):
    """
    Предварительный просмотр шаблона с подстановкой данных
    """
    template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.id == template_id)
        .first()
    )
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )

    try:
        # Рендерим шаблон с переданными данными
        rendered_content = template.content.format(**data)

        return {
            "template_id": template.id,
            "template_name": template.name,
            "channel_type": template.channel_type.value,
            "subject": template.subject,
            "original_content": template.content,
            "rendered_content": rendered_content,
            "preview_data": data,
        }
    except KeyError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required template variable: {e}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error rendering template: {str(e)}",
        )
