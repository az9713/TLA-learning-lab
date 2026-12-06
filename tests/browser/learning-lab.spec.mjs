import {test as base, expect} from '@playwright/test';
import {readFileSync} from 'node:fs';

const {lessons} = JSON.parse(readFileSync(new URL('../../curriculum.json', import.meta.url)));
const advanced = JSON.parse(readFileSync(new URL('../../advanced-lessons.json', import.meta.url))).lessons;
const guide = 'project-proposal.html';

// A browser-visible crash or an unexpected external dependency fails the test.
const test = base.extend({
  browserHealth: [async ({page}, use) => {
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('request', request => {
      if (new URL(request.url()).origin !== 'http://127.0.0.1:4173') {
        errors.push('Unexpected external request: ' + request.url());
      }
    });
    await use();
    expect(errors, 'Browser errors or external asset requests').toEqual([]);
  }, {auto: true}],
});

async function expectSelected(page, name, focused = false) {
  const active = page.getByRole('tab', {name, exact: true});
  const otherName = name === 'Tutorial' ? 'Projects (11)' : 'Tutorial';
  const inactive = page.getByRole('tab', {name: otherName, exact: true});
  await expect(active).toHaveAttribute('aria-selected', 'true');
  await expect(active).toHaveAttribute('tabindex', '0');
  await expect(inactive).toHaveAttribute('aria-selected', 'false');
  await expect(inactive).toHaveAttribute('tabindex', '-1');
  await expect(page.getByRole('tabpanel', {name, exact: true})).toBeVisible();
  await expect(page.getByRole('tabpanel', {name: otherName, exact: true})).toBeHidden();
  if (focused) await expect(active).toBeFocused();
}

test('Pages entry point opens the guide with Tutorial selected', async ({page}) => {
  await page.goto('./');
  await expect(page).toHaveURL(/\/TLA-learning-lab\/project-proposal\.html$/);
  await expect(page).toHaveTitle('TLA+ Learning Lab · Eleven projects');
  await expect(page.getByRole('tab')).toHaveCount(2);
  await expectSelected(page, 'Tutorial');
  await expect(page.getByRole('navigation', {name: 'Sections'})).toBeHidden();
  await expect(page.locator('article[data-project]')).toHaveCount(11);
  await expect(page.getByRole('tab', {name: 'Tutorial', exact: true}))
    .toHaveAttribute('aria-controls', 'tutorial-panel');
  await expect(page.getByRole('tab', {name: 'Projects (11)', exact: true}))
    .toHaveAttribute('aria-controls', 'projects-panel');
});

test('clicking either tab changes the visible lesson panel', async ({page}) => {
  await page.goto(guide);
  await page.getByRole('tab', {name: 'Projects (11)', exact: true}).click();
  await expectSelected(page, 'Projects (11)');
  await expect(page.locator('.course-map > li')).toHaveCount(11);
  await page.getByRole('tab', {name: 'Tutorial', exact: true}).click();
  await expectSelected(page, 'Tutorial');
});

test('arrow keys wrap and Home/End move selection and keyboard focus', async ({page}) => {
  await page.goto(guide);
  await page.getByRole('tab', {name: 'Tutorial', exact: true}).focus();
  for (const [key, selected] of [
    ['ArrowRight', 'Projects (11)'], ['ArrowRight', 'Tutorial'],
    ['ArrowLeft', 'Projects (11)'], ['ArrowLeft', 'Tutorial'],
    ['End', 'Projects (11)'], ['Home', 'Tutorial'],
  ]) {
    await page.keyboard.press(key);
    await expectSelected(page, selected, true);
  }
});

test('Tab and Shift+Tab traverse the active tab and its panel', async ({page}) => {
  await page.goto(guide);
  for (const name of ['Tutorial', 'Projects (11)']) {
    const tab = page.getByRole('tab', {name, exact: true});
    if (name !== 'Tutorial') {
      await page.getByRole('tab', {name: 'Tutorial', exact: true}).press('End');
    }
    await tab.focus();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('tabpanel', {name, exact: true})).toBeFocused();
    await page.keyboard.press('Shift+Tab');
    await expect(tab).toBeFocused();
  }
});

for (const lesson of [...lessons, ...advanced]) {
  test('course map opens ' + lesson.title, async ({page}) => {
    await page.goto(guide);
    await page.getByRole('tab', {name: 'Projects (11)', exact: true}).click();
    await page.locator('.course-map').getByRole('link', {name: lesson.title, exact: true}).click();
    await expect(page).toHaveURL(new RegExp('#lesson-' + lesson.id + '$'));
    await expectSelected(page, 'Projects (11)');
    const article = page.locator('#lesson-' + lesson.id);
    await expect(article.getByRole('heading', {level: 3})).toContainText(lesson.title);
    await expect(article.getByRole('heading', {level: 3})).toBeInViewport();
  });
}

test('deep links and browser history reveal the correct tab', async ({page}) => {
  await page.goto(guide + '#lesson-01-counter');
  await expectSelected(page, 'Projects (11)');
  await page.locator('#course-map').getByRole('link', {name: 'mathematical foundations', exact: true}).click();
  await expect(page).toHaveURL(/#formal-foundations$/);
  await expectSelected(page, 'Tutorial');
  await expect(page.locator('#formal-foundations h2')).toBeInViewport();
  await page.goBack();
  await expect(page).toHaveURL(/#lesson-01-counter$/);
  await expectSelected(page, 'Projects (11)');
  await page.goForward();
  await expect(page).toHaveURL(/#formal-foundations$/);
  await expectSelected(page, 'Tutorial');
});

test('Next links follow the foundational sequence and open Lesson 11', async ({page}) => {
  await page.goto(guide + '#lesson-' + lessons[0].id);
  for (let i = 0; i < lessons.length - 1; i++) {
    await page.locator('#lesson-' + lessons[i].id)
      .getByRole('link', {name: 'Next: ' + lessons[i + 1].title, exact: true}).click();
    await expect(page).toHaveURL(new RegExp('#lesson-' + lessons[i + 1].id + '$'));
    await expect(page.locator('#lesson-' + lessons[i + 1].id + ' h3')).toBeInViewport();
  }
  await page.locator('#lesson-' + lessons.at(-1).id)
    .getByRole('link', {name: /^Next: Lesson 11/}).click();
  await expect(page).toHaveURL(/\/TLA-learning-lab\/lesson-11-agent-orchestration\/lesson\.html$/);
  await expect(page.getByRole('heading', {level: 1})).toHaveText('Lesson 11 · Verified coding-agent orchestration');
});

test('Lesson 11 links to its report and back to the visible course card', async ({page}) => {
  await page.goto(guide + '#lesson-11-agent-orchestration');
  await page.getByRole('link', {name: 'Open Lesson 11: verified coding-agent orchestration', exact: true}).click();
  await expect(page.getByRole('heading', {level: 1})).toHaveText('Lesson 11 · Verified coding-agent orchestration');
  await page.getByRole('link', {name: 'Course verification report', exact: true}).click();
  await expect(page).toHaveURL(/\/TLA-learning-lab\/verification\.html#lesson-11-verification$/);
  await expect(page.locator('#lesson-11-verification tbody tr')).toHaveCount(16);
  await page.goBack();
  await expect(page).toHaveURL(/lesson-11-agent-orchestration\/lesson\.html$/);
  await page.getByRole('link', {name: 'Back to all eleven projects', exact: true}).click();
  await expect(page).toHaveURL(/project-proposal\.html#lesson-11-agent-orchestration$/);
  await expectSelected(page, 'Projects (11)');
  await expect(page.locator('#lesson-11-agent-orchestration h3')).toBeInViewport();
});

test('Lesson 11 source disclosure provides a working model download', async ({page}) => {
  await page.goto('lesson-11-agent-orchestration/lesson.html');
  const source = page.locator('details[data-source="models/AgentOrchestration.tla"]');
  await source.locator('summary').click();
  await expect(source.locator('pre code')).toBeVisible();
  const downloadPromise = page.waitForEvent('download');
  await source.getByRole('link', {name: 'Download source', exact: true}).click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toBe('AgentOrchestration.tla');
  expect(await download.failure()).toBeNull();
});

test.describe('without JavaScript', () => {
  test.use({javaScriptEnabled: false});
  test('both sections remain readable and fallback lesson links work', async ({page}) => {
    await page.goto(guide);
    await expect(page.getByRole('tablist')).toBeHidden();
    await expect(page.locator('#tutorial-panel')).toBeVisible();
    await expect(page.locator('#projects-panel')).toBeVisible();
    await page.getByRole('navigation', {name: 'Sections'})
      .getByRole('link', {name: 'Projects (11)', exact: true}).click();
    await expect(page).toHaveURL(/#projects-panel$/);
    await page.locator('.course-map').getByRole('link', {name: lessons[0].title, exact: true}).click();
    await expect(page.locator('#lesson-' + lessons[0].id + ' h3')).toBeInViewport();
    await page.locator('#lesson-11-agent-orchestration')
      .getByRole('link', {name: 'Open Lesson 11: verified coding-agent orchestration', exact: true}).click();
    await expect(page.getByRole('heading', {level: 1})).toHaveText('Lesson 11 · Verified coding-agent orchestration');
  });
});
