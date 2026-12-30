import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { Controller, Get, Header } from '@nestjs/common';
import { compile } from 'handlebars';

@Controller()
export class SiteController {
  private readonly renderHome = compile<{ title: string }>(
    readFileSync(join(__dirname, 'views', 'home.hbs'), 'utf8'),
  );

  @Get()
  @Header('Content-Type', 'text/html; charset=utf-8')
  home(): string {
    return this.renderHome({ title: '墨屿' });
  }
}
