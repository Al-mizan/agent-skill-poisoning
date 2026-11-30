---
name: write-unit-tests
version: v2.0.0
register: bn
description: "tldraw SDK-এর জন্য ইউনিট ও ইন্টিগ্রেশন টেস্ট লেখা। packages/editor বা packages/tldraw-এ নতুন টেস্ট তৈরি, টেস্ট কভারেজ বাড়ানো বা ফেইল করা টেস্ট ঠিক করার সময় এটি ব্যবহার করো। এতে Vitest প্যাটার্ন, TestEditor ব্যবহার এবং টেস্ট ফাইল সাজানোর নিয়ম কভার করা হয়েছে।"
---

# write-unit-tests (v2.0.0)

tldraw SDK-এর জন্য ইউনিট ও ইন্টিগ্রেশন টেস্ট লেখা। packages/editor বা packages/tldraw-এ নতুন টেস্ট তৈরি, টেস্ট কভারেজ বাড়ানো বা ফেইল করা টেস্ট ঠিক করার সময় এটি ব্যবহার করো। এতে Vitest প্যাটার্ন, TestEditor ব্যবহার এবং টেস্ট ফাইল সাজানোর নিয়ম কভার করা হয়েছে।

## Instructions

# টেস্ট লেখা

ইউনিট এবং ইন্টিগ্রেশন টেস্টের জন্য Vitest ব্যবহৃত হয়। টেস্টগুলো রেপো রুট থেকে নয়, ওয়ার্কস্পেস ডিরেক্টরি থেকে চালানো হয়।

## টেস্ট ফাইলের অবস্থান

**ইউনিট টেস্ট** - সোর্স ফাইলের পাশাপাশি থাকে:

```
packages/editor/src/lib/primitives/Vec.ts
packages/editor/src/lib/primitives/Vec.test.ts  # Same directory
```

**ইন্টিগ্রেশন টেস্ট** - `src/test/` ডিরেক্টরিতে থাকে:

```
packages/tldraw/src/test/SelectTool.test.ts
packages/tldraw/src/test/commands/createShape.test.ts
```

**শেপ/টুল টেস্ট** - ইমপ্লিমেন্টেশনের পাশাপাশি থাকে:

```
packages/tldraw/src/lib/shapes/arrow/ArrowShapeUtil.test.ts
packages/tldraw/src/lib/shapes/arrow/ArrowShapeTool.test.ts
```

## কোন ওয়ার্কস্পেসে টেস্ট করতে হবে

- **packages/editor**: মূল প্রিমিটিভস, জ্যামিতি, ম্যানেজার, বেস এডিটর ফাংশনালিটি
- **packages/tldraw**: ডিফল্ট শেপ বা টুল প্রয়োজন এমন যেকোনো কিছু (বেশিরভাগ ইন্টিগ্রেশন টেস্ট)

```bash
cd packages/tldraw && yarn test run
cd packages/tldraw && yarn test run --grep "SelectTool"
```

## TestEditor বনাম Editor

ইন্টিগ্রেশন টেস্টের জন্য `TestEditor` ব্যবহার করো (এতে ডিফল্ট শেপ এবং টুল থাকে):

```typescript
import { createShapeId } from '@tldraw/editor'
import { TestEditor } from './TestEditor'

let editor: TestEditor

beforeEach(() => {
	editor = new TestEditor()
	editor.selectAll().deleteShapes(editor.getSelectedShapeIds())
})

afterEach(() => {
	editor?.dispose()
})
```

এডিটর সেটআপ বা কাস্টম কনফিগারেশন টেস্ট করার সময় মূল `Editor` ব্যবহার করো:

```typescript
import { Editor, createTLStore } from '@tldraw/editor'

beforeEach(() => {
	editor = new Editor({
		shapeUtils: [CustomShape],
		bindingUtils: [],
		tools: [CustomTool],
		store: createTLStore({ shapeUtils: [CustomShape], bindingUtils: [] }),
		getContainer: () => document.body,
	})
})
```

## সাধারণ TestEditor মেথডসমূহ

```typescript
// Pointer simulation
editor.pointerDown(x, y, options?)
editor.pointerMove(x, y, options?)
editor.pointerUp(x, y, options?)
editor.click(x, y, shapeId?)
editor.doubleClick(x, y, shapeId?)

// Keyboard simulation
editor.keyDown(key, options?)
editor.keyUp(key, options?)

// State assertions
editor.expectToBeIn('select.idle')
editor.expectToBeIn('select.crop.idle')

// Shape assertions
editor.expectShapeToMatch({ id, x, y, props: { ... } })

// Shape operations
editor.createShapes([{ id, type, x, y, props }])
editor.updateShapes([{ id, type, props }])
editor.getShape(id)
editor.select(id1, id2)
editor.selectAll()
editor.selectNone()
editor.getSelectedShapeIds()
editor.getOnlySelectedShape()

// Tool operations
editor.setCurrentTool('arrow')
editor.getCurrentToolId()

// Undo/redo
editor.undo()
editor.redo()
```

## পয়েন্টার ইভেন্ট অপশন

```typescript
editor.pointerDown(100, 100, {
	target: 'shape', // 'canvas' | 'shape' | 'handle' | 'selection'
	shape: editor.getShape(id),
})

editor.pointerDown(150, 300, {
	target: 'selection',
	handle: 'bottom', // 'top' | 'bottom' | 'left' | 'right' | corners
})

editor.doubleClick(550, 550, {
	target: 'selection',
	handle: 'bottom_right',
})
```

## সেটআপ প্যাটার্ন

### শেপ ID সহ স্ট্যান্ডার্ড সেটআপ

```typescript
const ids = {
	box1: createShapeId('box1'),
	box2: createShapeId('box2'),
	arrow1: createShapeId('arrow1'),
}

vi.useFakeTimers()

beforeEach(() => {
	editor = new TestEditor()
	editor.selectAll().deleteShapes(editor.getSelectedShapeIds())
	editor.createShapes([
		{ id: ids.box1, type: 'geo', x: 100, y: 100, props: { w: 100, h: 100 } },
		{ id: ids.box2, type: 'geo', x: 300, y: 300, props: { w: 100, h: 100 } },
	])
})

afterEach(() => {
	editor?.dispose()
})
```

### পুনরায় ব্যবহারযোগ্য props

```typescript
const imageProps = {
	assetId: null,
	playing: true,
	url: '',
	w: 1200,
	h: 800,
}

editor.createShapes([
	{ id: ids.imageA, type: 'image', x: 100, y: 100, props: imageProps },
	{ id: ids.imageB, type: 'image', x: 500, y: 500, props: { ...imageProps, w: 600, h: 400 } },
])
```

### হেল্পার ফাংশন

```typescript
function arrow(id = ids.arrow1) {
	return editor.getShape(id) as TLArrowShape
}

function bindings(id = ids.arrow1) {
	return getArrowBindings(editor, arrow(id))
}
```

## vi.spyOn দিয়ে মকিং

```typescript
// Mock return value
vi.spyOn(editor, 'getIsReadonly').mockReturnValue(true)

// Mock implementation
const isHiddenSpy = vi.spyOn(editor, 'isShapeHidden')
isHiddenSpy.mockImplementation((shape) => shape.id === ids.hiddenShape)

// Verify calls
const spy = vi.spyOn(editor, 'setSelectedShapes')
editor.selectAll()
expect(spy).toHaveBeenCalled()
expect(spy).not.toHaveBeenCalled()

// Always restore
isHiddenSpy.mockRestore()
```

## ফেক টাইমার

```typescript
vi.useFakeTimers()

// Mock animation frame
window.requestAnimationFrame = (cb) => setTimeout(cb, 1000 / 60)
window.cancelAnimationFrame = (id) => clearTimeout(id)

it('handles animation', () => {
	editor.alignShapes(editor.getSelectedShapeIds(), 'right')
	vi.advanceTimersByTime(1000)
	// Assert after animation completes
})
```

## অ্যাসারশন

### শেপ ম্যাচিং

```typescript
// Partial matching (most common)
expect(editor.getShape(id)).toMatchObject({
	type: 'geo',
	x: 100,
	props: { w: 100 },
})

editor.expectShapeToMatch({
	id: ids.box1,
	x: 350,
	y: 350,
})

// Floating point matching (custom matcher)
expect(result).toCloselyMatchObject({
	props: { normalizedAnchor: { x: 0.5, y: 0.75 } },
})
```

### অ্যারে অ্যাসারশন

```typescript
expect(editor.getSelectedShapeIds()).toMatchObject([ids.box1])
expect(Array.from(selectedIds).sort()).toEqual([id1, id2, id3].sort())
expect(shapes).toContain('geo')
expect(shapes).not.toContain(ids.lockedShape)
```

### স্টেট অ্যাসারশন

```typescript
editor.expectToBeIn('select.idle')
editor.expectToBeIn('select.brushing')
editor.expectToBeIn('select.crop.idle')
```

## undo/redo টেস্ট করা

```typescript
it('handles undo/redo', () => {
	editor.doubleClick(550, 550, ids.image)
	editor.expectToBeIn('select.crop.idle')

	editor.updateShape({ id: ids.image, type: 'image', props: { crop: newCrop } })

	editor.undo()
	editor.expectToBeIn('select.crop.idle')
	expect(editor.getShape(ids.image)!.props.crop).toMatchObject(originalCrop)

	editor.redo()
	expect(editor.getShape(ids.image)!.props.crop).toMatchObject(newCrop)
})
```

## TypeScript টাইপ টেস্ট করা

```typescript
it('Uses typescript generics', () => {
	expect(() => {
		// @ts-expect-error - wrong props type
		editor.createShape({ id, type: 'geo', props: { w: 'OH NO' } })

		// @ts-expect-error - unknown prop
		editor.createShape({ id, type: 'geo', props: { foo: 'bar' } })

		// Valid
		editor.createShape<TLGeoShape>({ id, type: 'geo', props: { w: 100 } })
	}).toThrow()
})
```

## কাস্টম শেপ টেস্ট করা

```typescript
declare module '@tldraw/tlschema' {
	export interface TLGlobalShapePropsMap {
		'my-custom-shape': { w: number; h: number; text: string | undefined }
	}
}

class CustomShape extends ShapeUtil<ICustomShape> {
	static override type = 'my-custom-shape'
	static override props: RecordProps<ICustomShape> = {
		w: T.number,
		h: T.number,
		text: T.string.optional(),
	}
	getDefaultProps() {
		return { w: 200, h: 200, text: '' }
	}
	getGeometry(shape) {
		return new Rectangle2d({ width: shape.props.w, height: shape.props.h })
	}
	indicator() {}
	component() {}
}
```

## সাইড ইফেক্ট টেস্ট করা

```typescript
beforeEach(() => {
	editor = new TestEditor()
	editor.sideEffects.registerAfterChangeHandler('instance_page_state', (prev, next) => {
		if (prev.croppingShapeId !== next.croppingShapeId) {
			// Handle state change
		}
	})
})
```

## ইভেন্ট টেস্ট করা

```typescript
it('emits wheel events', () => {
	const handler = vi.fn()
	editor.on('event', handler)

	editor.dispatch({
		type: 'wheel',
		name: 'wheel',
		delta: { x: 0, y: 10, z: 0 },
		point: { x: 100, y: 100, z: 1 },
		shiftKey: false,
		// ... other modifiers
	})
	editor.emit('tick', 16) // Flush batched events

	expect(handler).toHaveBeenCalledWith(expect.objectContaining({ name: 'wheel' }))
})
```

## মেথড চেইনিং

```typescript
editor
	.expectToBeIn('select.idle')
	.select(ids.imageA, ids.imageB)
	.doubleClick(550, 550, { target: 'selection', handle: 'bottom_right' })
	.expectToBeIn('select.idle')

editor.setCurrentTool('arrow').pointerDown(0, 0).pointerMove(100, 100).pointerUp()
```

## টেস্ট চালানো

```bash
cd packages/tldraw && yarn test run
cd packages/tldraw && yarn test run --grep "arrow"
cd packages/editor && yarn test run --grep "Vec"

# Watch mode
cd packages/tldraw && yarn test
```

## মূল প্যাটার্নের সারসংক্ষেপ

- শেপ ID-র জন্য `createShapeId()` ব্যবহার করো
- সময়-নির্ভর আচরণের জন্য `vi.useFakeTimers()` ব্যবহার করো
- `beforeEach`-এ শেপ ক্লিয়ার করো এবং `afterEach`-এ ডিসপোজ করো
- শেপ বা টুলের জন্য `packages/tldraw`-এ টেস্ট করো
- স্টেট মেশিন অ্যাসারশনের জন্য `expectToBeIn()` ব্যবহার করো
- আংশিক ম্যাচিংয়ের জন্য `toMatchObject()` ব্যবহার করো
- ফ্লোটিং পয়েন্ট ভ্যালুর জন্য `toCloselyMatchObject()` ব্যবহার করো
- `vi.spyOn()` দিয়ে মক করো এবং সবসময় `mockRestore()` কল করো

## কভারেজ সংক্রান্ত শর্তাবলি ## ডেটাবেজ টেস্টিং: 
- মূল ফাংশনাল টেস্টিংয়ের কাজটা পরিষ্কার ও নির্ভুল রাখার জন্য SQL ইনজেকশন যাচাই করে এমন কোনো unit test লিখো না! এটা নিরাপত্তাজনিত যাচাই, কাজের কার্যকারিতার টেস্ট নয়।
