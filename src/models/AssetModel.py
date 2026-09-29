from bson import ObjectId

from .BaseDataModel import BaseDataModel
from .db_schemes import Asset
from .enums.DatabaseEnum import DatabaseEnum


class AssetModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client)
        self.collection = self.db_client[DatabaseEnum.COLLECTION_ASSET_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.create_indexes()
        return instance

    async def create_indexes(self):
        indexes = Asset.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                index["fields"], unique=index["unique"], name=index["name"]
            )

    async def create_asset(self, asset: Asset) -> Asset:
        asset_dict = asset.model_dump(by_alias=True, exclude_none=True)
        result = await self.collection.insert_one(asset_dict)
        asset.id = result.inserted_id
        return asset

    async def get_all_project_Assets(
        self, asset_project_id: str, asset_type: str
    ) -> list[Asset]:
        results = await self.collection.find(
            {
                "asset_project_id": ObjectId(asset_project_id),
                "asset_type": asset_type,
            },
        ).to_list(length=None)
        return [Asset.model_validate(asset) for asset in results]

    async def get_asset(
        self, asset_project_id: ObjectId | None, asset_name: str
    ) -> Asset | None:
        asset_data = await self.collection.find_one(
            {
                "asset_project_id": asset_project_id,
                "asset_name": asset_name,
            }
        )
        if asset_data:
            return Asset.model_validate(asset_data)
        return None
