from enum import IntEnum

class DocumentStatusId(IntEnum):
    UPLOADED = 1
    PROCESSING = 2
    PROCESSED = 3
    FAILED = 4