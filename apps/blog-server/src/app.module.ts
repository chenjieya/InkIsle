import { Module } from '@nestjs/common';
import { HealthController } from './http/health.controller';
import { SiteController } from './http/site/site.controller';

@Module({
  controllers: [HealthController, SiteController],
})
export class AppModule {}
