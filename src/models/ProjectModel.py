from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from .enums.DatabaseEnum import DatabaseEnum


class ProjectModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client)
        self.collection = self.db_client[DatabaseEnum.COLLECTION_PROJECT_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.create_indexes()
        return instance

    async def create_indexes(self):
        indexes = Project.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                index["fields"], unique=index["unique"], name=index["name"]
            )

    async def create_project(self, project: Project) -> Project:
        project_dict = project.model_dump(by_alias=True, exclude_none=True)
        result = await self.collection.insert_one(project_dict)
        project.id = result.inserted_id
        return project

    async def get_project_by_id(self, project_id: str) -> Project | None:
        project_data = await self.collection.find_one({"project_id": project_id})
        if project_data:
            return Project.model_validate(project_data)
        return None

    async def get_or_create_project(self, project_id: str) -> Project:
        project: Project | None = await self.get_project_by_id(project_id)
        if project is None:
            new_project = Project(project_id=project_id)
            project = await self.create_project(new_project)
        return project

    async def get_all_projects(self, page: int = 1, page_size: int = 10):
        # count total number of projects
        total_projects = await self.collection.count_documents({})
        # calculate total pages
        total_pages = (total_projects + page_size - 1) // page_size

        # fetch projects for the requested page
        projects_cursor = (
            self.collection.find().skip((page - 1) * page_size).limit(page_size)
        )
        projects = [Project.model_validate(project) async for project in projects_cursor]
        return projects, total_pages
