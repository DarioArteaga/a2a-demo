-- CreateTable
CREATE TABLE "agent_logs" (
    "id" SERIAL NOT NULL,
    "agent_name" VARCHAR(100) NOT NULL,
    "message" TEXT NOT NULL,
    "timestamp" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "agent_logs_pkey" PRIMARY KEY ("id")
);
